import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';
import { LoginComponent } from './login.component';
import { AuthService } from '../../services/auth.service';

describe('LoginComponent', () => {
  let component: LoginComponent;
  let fixture: ComponentFixture<LoginComponent>;
  let authServiceSpy: jasmine.SpyObj<AuthService>;
  let router: Router;

  beforeEach(async () => {
    authServiceSpy = jasmine.createSpyObj('AuthService', ['loginWithEmail']);

    await TestBed.configureTestingModule({
      imports: [LoginComponent],
      providers: [
        { provide: AuthService, useValue: authServiceSpy },
        provideRouter([])
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(LoginComponent);
    component = fixture.componentInstance;
    router = TestBed.inject(Router);
    spyOn(router, 'navigate');
    fixture.detectChanges();
  });

  it('deve ser instanciado com sucesso', () => {
    expect(component).toBeTruthy();
  });

  it('deve inicializar com o formulário inválido', () => {
    expect(component.loginForm.valid).toBe(false);
  });

  it('não deve efetuar login por email se o formulário for inválido', async () => {
    await component.loginEmail();

    expect(authServiceSpy.loginWithEmail).not.toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
  });

  it('deve autenticar por email/senha e redirecionar para /admin quando o formulário for válido', async () => {
    authServiceSpy.loginWithEmail.and.resolveTo({} as any);

    component.loginForm.setValue({
      email: 'admin@mariaizabela.com.br',
      password: 'senhaSegura123'
    });

    await component.loginEmail();

    expect(authServiceSpy.loginWithEmail).toHaveBeenCalledWith('admin@mariaizabela.com.br', 'senhaSegura123');
    expect(router.navigate).toHaveBeenCalledWith(['/admin']);
  });

  it('deve capturar erro e exibir mensagem amigável se a autenticação falhar', async () => {
    authServiceSpy.loginWithEmail.and.rejectWith(new Error('Auth failed'));

    component.loginForm.setValue({
      email: 'admin@mariaizabela.com.br',
      password: 'senhaIncorreta'
    });

    await component.loginEmail();

    expect(authServiceSpy.loginWithEmail).toHaveBeenCalled();
    expect(router.navigate).not.toHaveBeenCalled();
    expect(component.errorMessage).toContain('E-mail ou senha inválidos');
  });
});
