import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { of } from 'rxjs';
import { map, switchMap, take } from 'rxjs/operators';
import { AuthService } from '../services/auth.service';

export const authGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  const router = inject(Router);

  return authService.user$.pipe(
    take(1),
    switchMap((currentUser) => {
      if (!currentUser) {
        return of(router.createUrlTree(['/login']));
      }
      return authService.isAdmin$.pipe(
        take(1),
        map((isAdmin) =>
          isAdmin
            ? true
            : router.createUrlTree(['/login'], { queryParams: { reason: 'forbidden' } })
        )
      );
    })
  );
};
