import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { Contato } from './contato';

describe('ContatoComponent', () => {
  let component: Contato;
  let fixture: ComponentFixture<Contato>;
  let httpMock: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [Contato],
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        provideRouter([])
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(Contato);
    component = fixture.componentInstance;
    httpMock = TestBed.inject(HttpTestingController);
    fixture.detectChanges();
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('deve ser instanciado com sucesso', () => {
    expect(component).toBeTruthy();
  });

  it('deve inicializar o formulário inválido', () => {
    expect(component.contactForm.valid).toBe(false);
  });

  it('deve validar e acusar erro quando o formulário for submetido inválido', () => {
    component.onSubmit();
    expect(component.feedbackType).toBe('error');
    expect(component.submissionMessage).toContain('Por favor, preencha seu nome');
  });

  it('deve enviar a mensagem com assunto selecionado quando os campos forem válidos', () => {
    component.selectSubject('Parceria');
    component.contactForm.setValue({
      nome: 'Maria Leitora',
      email: 'leitora@teste.com',
      mensagem: 'Excelente trabalho no portal editorial!'
    });

    expect(component.contactForm.valid).toBe(true);

    component.onSubmit();
    expect(component.isSubmitting).toBe(true);

    const req = httpMock.expectOne('https://formspree.io/f/mwpnpgrg');
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({
      nome: 'Maria Leitora',
      email: 'leitora@teste.com',
      mensagem: '[Parceria] Excelente trabalho no portal editorial!'
    });

    req.flush({ ok: true });

    expect(component.isSubmitting).toBe(false);
    expect(component.feedbackType).toBe('success');
    expect(component.submissionMessage).toContain('Parceria');
  });
});
