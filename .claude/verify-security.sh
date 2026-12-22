#!/bin/sh
# Fonte canônica: templates/harness/verify-security.sh (guia-construcao-harness.md HN3-16) — instalado em .claude/ pelo /setup
# Estritamente POSIX sh (compatível com dash no Linux, sh/bash no macOS e Git Bash no Windows).
# Defesa em profundidade: o gate autoritativo é o workflow de CI (security.yml). Fail-closed SOMENTE para
# comandos de promoção (commit/push/merge/pr): se não for possível interpretar a entrada, bloqueia (exit 2).
# Varre o conteúdo que sai (index no commit, HEAD no push), não a worktree.

input=$(cat)
PYTHON_BIN=$(command -v python3 || command -v python || true)

# Palavras soltas, não a gramática do git: falso positivo só custa uma varredura; o bloqueio exige achado real.
TOOL_RE='(^|[^[:alnum:]_.-])(git|gh|hub)([^[:alnum:]_-]|$)'
COMMIT_RE='(^|[^[:alnum:]_-])(commit|commit-tree|am|cherry-pick)([^[:alnum:]_-]|$)'
PROMOTE_RE='(^|[^[:alnum:]_-])(push|merge|send-pack|pulls)([^[:alnum:]_-]|$)|(^|[^[:alnum:]_-])pr[^[:alnum:]_-]+(create|new|merge)([^[:alnum:]_-]|$)'

# Extrai .tool_input.command com jq; sem jq, com python3.
PARSED=0
COMMAND=""
if command -v jq >/dev/null 2>&1 && _cmd=$(printf '%s' "$input" | jq -r '.tool_input.command // empty' 2>/dev/null); then
  COMMAND="$_cmd"
  PARSED=1
elif [ -n "$PYTHON_BIN" ] && _cmd=$(printf '%s' "$input" | "$PYTHON_BIN" -c 'import json,sys; print((json.load(sys.stdin).get("tool_input") or {}).get("command") or "")' 2>/dev/null); then
  COMMAND="$_cmd"
  PARSED=1
fi

if [ "$PARSED" -eq 0 ]; then
  if printf '%s' "$input" | grep -qE "$TOOL_RE"; then
    echo "🔴 [BLOQUEIO DE SEGURANÇA] Entrada do hook ilegível (jq e python3 ausentes ou JSON inválido) em comando com git/gh: bloqueando (fail-closed)." >&2
    exit 2
  fi
  exit 0
fi

# Fast-exit para comandos sem git/gh/hub
printf '%s' "$COMMAND" | grep -qE "$TOOL_RE" || exit 0

IS_COMMIT=0
IS_PROMOTE=0
printf '%s' "$COMMAND" | grep -qE "$COMMIT_RE" && IS_COMMIT=1
printf '%s' "$COMMAND" | grep -qE "$PROMOTE_RE" && IS_PROMOTE=1

if ! command -v git >/dev/null 2>&1; then
  [ "$IS_COMMIT" -eq 0 ] && [ "$IS_PROMOTE" -eq 0 ] && exit 0
  echo "🔴 [BLOQUEIO DE SEGURANÇA] git não encontrado para inspecionar arquivos alterados." >&2
  exit 2
fi

ROOT="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
# git -C <dir> aponta para outro repositório: o gate segue o comando
_cdir=$(printf '%s\n' "$COMMAND" | sed -n \
  -e 's/.*git[[:space:]][[:space:]]*-C[[:space:]][[:space:]]*"\([^"]*\)".*/\1/p' -e 't' \
  -e "s/.*git[[:space:]][[:space:]]*-C[[:space:]][[:space:]]*'\([^']*\)'.*/\1/p" -e 't' \
  -e 's/.*git[[:space:]][[:space:]]*-C[[:space:]][[:space:]]*\([^[:space:];&|)]*\).*/\1/p' | head -n 1)
if [ -n "$_cdir" ]; then
  case "$_cdir" in
    /*) ;;
    *) _cdir="$ROOT/$_cdir" ;;
  esac
  _top=$(git -C "$_cdir" rev-parse --show-toplevel 2>/dev/null || true)
  [ -n "$_top" ] && ROOT="$_top"
fi

# Alias do git (git ci = commit) só é resolvido quando não há verbo explícito
if [ "$IS_COMMIT" -eq 0 ] && [ "$IS_PROMOTE" -eq 0 ]; then
  ALIASES=$(git -C "$ROOT" config --get-regexp '^alias\.' 2>/dev/null | grep -E "$COMMIT_RE|$PROMOTE_RE" | sed 's/^alias\.\([^[:space:]]*\).*/\1/')
  for _a in $ALIASES; do
    if printf '%s' "$COMMAND" | grep -qE "(^|[^[:alnum:]_-])${_a}([^[:alnum:]_-]|$)"; then
      IS_COMMIT=1
      IS_PROMOTE=1
    fi
  done
fi

if [ "$IS_COMMIT" -eq 0 ] && [ "$IS_PROMOTE" -eq 0 ]; then
  exit 0
fi

if ! git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
  echo "🔴 [BLOQUEIO DE SEGURANÇA] Diretório '$ROOT' não é um repositório Git válido (fail-closed)." >&2
  exit 2
fi

if [ -z "$PYTHON_BIN" ]; then
  echo "🔴 [BLOQUEIO DE SEGURANÇA] python3/python não encontrado para executar security_scan.py." >&2
  exit 2
fi

# O scanner ao lado do hook vem primeiro: a cópia do projeto é editável pelo próprio agente
SCANNER=""
for candidate in \
  "$(dirname "$0")/security_scan.py" \
  "$ROOT/.claude/security_scan.py" \
  "$ROOT/templates/harness/security_scan.py" \
  "$ROOT/.agents/ai-guides/templates/harness/security_scan.py"; do
  if [ -f "$candidate" ]; then
    SCANNER="$candidate"
    break
  fi
done

if [ -z "$SCANNER" ]; then
  echo "🔴 [BLOQUEIO DE SEGURANÇA] security_scan.py não encontrado no projeto. Reinstale o harness via /setup." >&2
  exit 2
fi

# Base = merge-base com o upstream ou com dev/main; igual a HEAD significa que não há commit novo a varrer
resolve_base_commit() {
  _cb=$(git -C "$ROOT" rev-parse --abbrev-ref HEAD 2>/dev/null || true)
  for _ref in '@{upstream}' origin/dev origin/main dev main; do
    [ "$_ref" = "$_cb" ] && continue
    _bs=$(git -C "$ROOT" merge-base "$_ref" HEAD 2>/dev/null || true)
    if [ -n "$_bs" ]; then
      printf '%s' "$_bs"
      return 0
    fi
  done
  return 1
}

TMP=$(mktemp -d "${TMPDIR:-/tmp}/verify-security.XXXXXX") || {
  echo "🔴 [BLOQUEIO DE SEGURANÇA] Não foi possível criar diretório temporário (fail-closed)." >&2
  exit 2
}
trap 'rm -rf "$TMP"' EXIT
TREE="$TMP/tree"

NL='
'
CODE_NL=""
SECRET_NL=""
QUOTED=0
FS_ERR=0

append_nl() {
  case "${NL}$1${NL}" in
    *"${NL}$2${NL}"*) printf '%s' "$1"; return 0 ;;
  esac
  if [ -z "$1" ]; then printf '%s' "$2"; else printf '%s%s%s' "$1" "$NL" "$2"; fi
}

# Copia para $TREE/<origem>/ a versão que vai sair: $1 = "wt" (worktree), ":" (index) ou "HEAD:".
# Cada origem tem subpasta própria: index e worktree são varridos juntos, um não esconde o outro.
stage_file() {
  _f="$2"
  [ -z "$_f" ] && return 0
  case "$_f" in
    \"*) QUOTED=1; return 0 ;;
  esac
  case "$1" in
    wt) _tag=wt ;;
    :) _tag=idx ;;
    *) _tag=head ;;
  esac
  _dst="$TREE/$_tag/$_f"
  [ -e "$_dst" ] && return 0
  mkdir -p "$(dirname "$_dst")" || { FS_ERR=1; return 0; }
  if [ "$1" = wt ]; then
    [ -f "$ROOT/$_f" ] || return 0
    cp "$ROOT/$_f" "$_dst" || { FS_ERR=1; return 0; }
  else
    # ponytail: falha aqui é gitlink (submódulo), que não tem conteúdo a varrer
    git -C "$ROOT" show "$1$_f" > "$_dst" 2>/dev/null || { rm -f "$_dst"; return 0; }
  fi
  case "$_f" in
    # Docs, Markdown e fixtures de teste (exemplos inseguros de propósito): só regras de segredo
    docs/*|*.md|skills/setup/tests/*) SECRET_NL=$(append_nl "$SECRET_NL" "./$_tag/$_f") ;;
    *) CODE_NL=$(append_nl "$CODE_NL" "./$_tag/$_f") ;;
  esac
}

stage_list() {
  while IFS= read -r _l; do
    stage_file "$1" "$_l"
  done <<EOF
$2
EOF
}

if [ "$IS_COMMIT" -eq 1 ]; then
  STAGED=$(git -c core.quotepath=false -C "$ROOT" diff --cached --name-only --diff-filter=ACMRT 2>/dev/null || true)
  # git add && git commit, commit -a/--all ou arquivos posicionais: o conteúdo da worktree também vai sair
  if printf '%s' "$COMMAND" | grep -qE '(^|[^[:alnum:]_-])add([^[:alnum:]_-]|$)' || \
     printf '%s' "$COMMAND" | grep -qE 'commit.*[[:space:]](-[a-zA-Z]*a[a-zA-Z]*|--all)([[:space:]]|$)' || \
     printf '%s' "$COMMAND" | grep -qE 'commit[[:space:]].*([[:space:]]--[[:space:]]|\.[a-zA-Z0-9]+)'; then
    stage_list wt "$STAGED"
    stage_list wt "$(git -c core.quotepath=false -C "$ROOT" diff --name-only --diff-filter=ACMRT 2>/dev/null || true)"
    stage_list wt "$(git -c core.quotepath=false -C "$ROOT" ls-files --others --exclude-standard 2>/dev/null || true)"
  fi
  stage_list : "$STAGED"
fi

if [ "$IS_PROMOTE" -eq 1 ] && git -C "$ROOT" rev-parse --verify HEAD >/dev/null 2>&1; then
  BASE_COMMIT=$(resolve_base_commit || true)
  if [ -n "$BASE_COMMIT" ]; then
    BRANCH_LIST=$(git -c core.quotepath=false -C "$ROOT" diff --name-only --diff-filter=ACMRT "$BASE_COMMIT...HEAD" 2>/dev/null || true)
  else
    # Sem base conhecida (primeiro push): tudo o que está em HEAD sai
    BRANCH_LIST=$(git -c core.quotepath=false -C "$ROOT" ls-tree -r --name-only HEAD 2>/dev/null || true)
  fi
  stage_list HEAD: "$BRANCH_LIST"
fi

if [ "$QUOTED" -eq 1 ] || [ "$FS_ERR" -eq 1 ]; then
  echo "🔴 [BLOQUEIO DE SEGURANÇA] Arquivo com nome não suportado (aspas, barra invertida ou quebra de linha) ou falha ao copiar para varredura (fail-closed)." >&2
  exit 2
fi

SCAN_RC=0
SCAN_OUT=""
run_scan() {
  # $1 = lista separada por quebra de linha; demais argumentos vão para o scanner
  _lista="$1"
  shift
  [ -z "$_lista" ] && return 0
  _old_ifs="$IFS"
  IFS="$NL"
  set -f
  # shellcheck disable=SC2086
  set -- "$@" --paths $_lista
  set +f
  IFS="$_old_ifs"
  _out=$("$PYTHON_BIN" "$SCANNER" "$TREE" --fail-on high --output compact "$@" 2>&1) || SCAN_RC=1
  SCAN_OUT="${SCAN_OUT}${_out}${NL}"
}

run_scan "$CODE_NL"
run_scan "$SECRET_NL" --scan-type secrets

if [ "$SCAN_RC" -ne 0 ]; then
  echo "🔴 [BLOQUEIO DE SEGURANÇA] Vulnerabilidades HIGH/CRITICAL detectadas no conteúdo que vai sair:" >&2
  printf '%s' "$SCAN_OUT" >&2
  echo "Corrija os apontamentos ou justifique falso positivo com '# nosec: <motivo>' ou '// nosec: <motivo>' na linha." >&2
  exit 2
fi

exit 0
