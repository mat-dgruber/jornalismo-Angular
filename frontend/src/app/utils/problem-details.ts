import { HttpErrorResponse } from '@angular/common/http';

export interface ProblemDetailsFieldError {
  field: string;
  message: string;
}

export interface ProblemDetails {
  type?: string;
  title?: string;
  status?: number;
  detail?: string;
  instance?: string;
  errors?: ProblemDetailsFieldError[];
}

export function extractProblemMessage(
  error: unknown,
  fallback = 'Ocorreu um erro inesperado. Tente novamente.'
): string {
  if (!(error instanceof HttpErrorResponse)) {
    return fallback;
  }

  const body = error.error;
  if (body && typeof body === 'object') {
    const problem = body as ProblemDetails;
    if (Array.isArray(problem.errors) && problem.errors.length > 0) {
      return problem.errors
        .map((e) => (e.field ? `${e.field}: ${e.message}` : e.message))
        .join(' ');
    }
    if (typeof problem.detail === 'string' && problem.detail.trim()) {
      return problem.detail;
    }
    if (typeof problem.title === 'string' && problem.title.trim()) {
      return problem.title;
    }
  }

  if (typeof body === 'string' && body.trim()) {
    return body;
  }

  return fallback;
}
