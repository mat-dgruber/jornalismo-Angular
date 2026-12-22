import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { timer } from 'rxjs';
import { retry, timeout } from 'rxjs/operators';
import { environment } from '../../environments/environment';

const API_TIMEOUT_MS = 10_000;
const MAX_GET_RETRIES = 2;

export const resilienceInterceptor: HttpInterceptorFn = (req, next) => {
  if (!req.url.startsWith(environment.apiUrl)) {
    return next(req);
  }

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

  return stream$;
};
