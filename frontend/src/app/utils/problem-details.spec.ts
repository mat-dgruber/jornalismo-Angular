import { HttpErrorResponse } from '@angular/common/http';
import { extractProblemMessage } from './problem-details';

describe('extractProblemMessage', () => {
  it('formats RFC 9457 field errors array', () => {
    const err = new HttpErrorResponse({
      status: 400,
      error: {
        title: 'Validation Error',
        errors: [
          { field: 'title', message: 'Campo obrigatório.' },
          { field: '', message: 'Erro geral.' },
        ],
      },
    });

    expect(extractProblemMessage(err)).toBe('title: Campo obrigatório. Erro geral.');
  });

  it('returns detail when present', () => {
    const err = new HttpErrorResponse({
      status: 403,
      error: { detail: 'Apenas administradores podem editar.' },
    });

    expect(extractProblemMessage(err)).toBe('Apenas administradores podem editar.');
  });

  it('returns title when detail is absent', () => {
    const err = new HttpErrorResponse({
      status: 404,
      error: { title: 'Não encontrado' },
    });

    expect(extractProblemMessage(err)).toBe('Não encontrado');
  });

  it('returns string body when present', () => {
    const err = new HttpErrorResponse({
      status: 500,
      error: 'Erro textual',
    });

    expect(extractProblemMessage(err)).toBe('Erro textual');
  });

  it('returns fallback for empty HttpErrorResponse body', () => {
    const err = new HttpErrorResponse({
      status: 500,
      error: null,
    });

    expect(extractProblemMessage(err, 'fallback-http')).toBe('fallback-http');
  });

  it('returns fallback for non-HTTP errors', () => {
    expect(extractProblemMessage(new Error('boom'), 'fallback')).toBe('fallback');
  });
});
