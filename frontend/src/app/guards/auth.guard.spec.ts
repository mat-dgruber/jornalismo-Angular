import { TestBed } from '@angular/core/testing';
import { Router, ActivatedRouteSnapshot, RouterStateSnapshot, UrlTree } from '@angular/router';
import { User } from '@angular/fire/auth';
import { of } from 'rxjs';
import { authGuard } from './auth.guard';
import { AuthService } from '../services/auth.service';

describe('authGuard', () => {
  let routerSpy: jasmine.SpyObj<Router>;
  let authServiceSpy: { user$: any; isAdmin$: any };

  const mockRoute = {} as ActivatedRouteSnapshot;
  const mockState = {} as RouterStateSnapshot;
  const loginTree = {} as UrlTree;
  const forbiddenTree = {} as UrlTree;

  beforeEach(() => {
    routerSpy = jasmine.createSpyObj('Router', ['createUrlTree']);
    routerSpy.createUrlTree.and.callFake((commands, extras) =>
      extras?.queryParams?.['reason'] === 'forbidden' ? forbiddenTree : loginTree
    );
    authServiceSpy = { user$: of(null), isAdmin$: of(false) };

    TestBed.configureTestingModule({
      providers: [
        { provide: Router, useValue: routerSpy },
        { provide: AuthService, useValue: authServiceSpy },
      ],
    });
  });

  it('deve permitir a ativação quando o usuário for admin autenticado', (done) => {
    const mockUser = { uid: '123', email: 'admin@mariaizabela.com.br' } as User;
    authServiceSpy.user$ = of(mockUser);
    authServiceSpy.isAdmin$ = of(true);

    TestBed.runInInjectionContext(() => {
      const result$ = authGuard(mockRoute, mockState) as any;
      result$.subscribe((result: boolean | UrlTree) => {
        expect(result).toBe(true);
        expect(routerSpy.createUrlTree).not.toHaveBeenCalled();
        done();
      });
    });
  });

  it('deve retornar UrlTree para /login quando não houver usuário autenticado', (done) => {
    authServiceSpy.user$ = of(null);

    TestBed.runInInjectionContext(() => {
      const result$ = authGuard(mockRoute, mockState) as any;
      result$.subscribe((result: boolean | UrlTree) => {
        expect(result).toBe(loginTree);
        expect(routerSpy.createUrlTree).toHaveBeenCalledWith(['/login']);
        done();
      });
    });
  });

  it('deve retornar UrlTree com reason=forbidden quando autenticado sem privilégio admin', (done) => {
    const mockUser = { uid: '456', email: 'reader@example.com' } as User;
    authServiceSpy.user$ = of(mockUser);
    authServiceSpy.isAdmin$ = of(false);

    TestBed.runInInjectionContext(() => {
      const result$ = authGuard(mockRoute, mockState) as any;
      result$.subscribe((result: boolean | UrlTree) => {
        expect(result).toBe(forbiddenTree);
        expect(routerSpy.createUrlTree).toHaveBeenCalledWith(['/login'], {
          queryParams: { reason: 'forbidden' },
        });
        done();
      });
    });
  });
});
