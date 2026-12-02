import { CommonModule, isPlatformBrowser } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Component, Inject, OnDestroy, OnInit, PLATFORM_ID } from '@angular/core';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { SeoService } from '../../services/seo.service';

@Component({
  selector: 'app-contato',
  imports: [ReactiveFormsModule, CommonModule, RouterModule],
  templateUrl: './contato.html',
  styleUrl: './contato.css'
})
export class Contato implements OnInit, OnDestroy {
  contactForm!: FormGroup;
  isSubmitting = false;
  submissionMessage = '';
  feedbackType: 'success' | 'error' | null = null;

  readonly contactEmail = 'contato@mariaizabela.com.br';
  readonly lattesUrl = 'https://lattes.cnpq.br/5526357506410764';
  readonly subjectOptions = ['Editorial', 'Convite', 'Parceria', 'Outro'];
  selectedSubject = 'Editorial';
  emailCopied = false;
  private copyTimer?: ReturnType<typeof setTimeout>;

  constructor(
    private fb: FormBuilder,
    private http: HttpClient,
    private seoService: SeoService,
    @Inject(PLATFORM_ID) private platformId: object
  ) {}

  ngOnInit(): void {
    this.seoService.updateSeo({
      title: 'Maria Izabela | Contato',
      description:
        'Entre em contato com Maria Izabela para pautas editoriais, reportagens, palestras e parcerias institucionais.',
      url: '/contato'
    });

    this.contactForm = this.fb.group({
      nome: ['', [Validators.required, Validators.minLength(2)]],
      email: ['', [Validators.required, Validators.email]],
      mensagem: ['', [Validators.required, Validators.minLength(10)]]
    });
  }

  ngOnDestroy(): void {
    if (this.copyTimer) {
      clearTimeout(this.copyTimer);
    }
  }

  selectSubject(subject: string): void {
    this.selectedSubject = subject;
  }

  async copyEmail(): Promise<void> {
    if (!isPlatformBrowser(this.platformId)) {
      return;
    }

    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(this.contactEmail);
        this.emailCopied = true;
        if (this.copyTimer) {
          clearTimeout(this.copyTimer);
        }
        this.copyTimer = setTimeout(() => {
          this.emailCopied = false;
        }, 2500);
      }
    } catch {
      // Fallback: email stays visible in the card
    }
  }

  onSubmit(): void {
    if (this.contactForm.invalid) {
      this.contactForm.markAllAsTouched();
      this.feedbackType = 'error';
      this.submissionMessage =
        'Por favor, preencha seu nome, e-mail válido e mensagem (mínimo 10 caracteres).';
      return;
    }

    this.isSubmitting = true;
    this.submissionMessage = '';
    this.feedbackType = null;

    const { nome, email, mensagem } = this.contactForm.value;
    const payload = {
      nome,
      email,
      mensagem: `[${this.selectedSubject}] ${mensagem}`
    };

    this.http.post('https://formspree.io/f/mwpnpgrg', payload).subscribe({
      next: () => {
        this.feedbackType = 'success';
        this.submissionMessage = `Obrigada, ${nome}! Sua mensagem sobre "${this.selectedSubject}" foi enviada.`;
        this.isSubmitting = false;
        this.contactForm.reset();
      },
      error: () => {
        this.feedbackType = 'error';
        this.submissionMessage =
          'Não foi possível enviar no momento. Tente copiar o e-mail direto ao lado.';
        this.isSubmitting = false;
      }
    });
  }
}
