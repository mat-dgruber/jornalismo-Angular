import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { MessageService } from 'primeng/api';
import { throwError, timer, TimeoutError } from 'rxjs';
import { catchError, retry, timeout } from 'rxjs/operators';
import { environment } from '../../environments/environment';
import { extractProblemMessage } from '../utils/problem-details';

const API_TIMEOUT_MS = 10_000;
const MAX_GET_RETRIES = 2;

export const resilienceInterceptor: HttpInterceptorFn = (req, next) => {
  if (!req.url.startsWith(environment.apiUrl)) {
    return next(req);
  }

  const messageService = inject(MessageService, { optional: true });
  let stream$ = next(req).pipe(timeout(API_TIMEOUT_MS));

  if (req.method === 'GET') {
    stream$ = stream$.pipe(
      retry({
        count: MAX_GET_RETRIES,
        delay: (error: unknown, retryCount: number) => {
          if (error instanceof HttpErrorResponse && error.status >= 500) {
            const baseMs = 200 * Math.pow(2, retryCount - 1);
            const jitterMs = Math.floor(Math.random() * 100);
            return timer(baseMs + jitterMs);
          }
          throw error;
        },
      })
    );
  }

  return stream$.pipe(
    catchError((error: unknown) => {
      if (messageService && !req.url.endsWith('/api/auth/me/')) {
        if (error instanceof TimeoutError) {
          messageService.add({
            severity: 'error',
            summary: 'Tempo esgotado',
            detail: 'O servidor demorou para responder. Tente novamente.',
            life: 6000,
          });
        } else if (error instanceof HttpErrorResponse) {
          const detail =
            error.status === 0
              ? 'Não foi possível conectar ao servidor.'
              : error.status === 401 || error.status === 403
                ? 'Sua sessão expirou ou você não tem permissão para esta ação.'
                : extractProblemMessage(error, 'Ocorreu um erro ao processar sua solicitação.');
          messageService.add({
            severity: 'error',
            summary: error.status >= 400 && error.status < 500 ? 'Atenção' : 'Erro',
            detail,
            life: 6000,
          });
        }
      }
      return throwError(() => error);
    })
  );
};
