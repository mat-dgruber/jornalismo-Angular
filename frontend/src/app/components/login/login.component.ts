import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AuthService } from '../../services/auth.service';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { SeoService } from '../../services/seo.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  templateUrl: './login.component.html',
  styleUrl: './login.component.css'
})
export class LoginComponent {
  authService = inject(AuthService);
  router = inject(Router);
  fb = inject(FormBuilder);
  private route = inject(ActivatedRoute);
  private seoService = inject(SeoService);

  isSubmitting = false;
  errorMessage = '';

  loginForm = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', Validators.required]
  });

  constructor() {
    this.seoService.updateSeo({
      title: 'Acesso Administrativo',
      description: 'Área restrita para gerenciamento de conteúdo do portal Maria Izabela.',
      url: '/login',
      robots: 'noindex, nofollow'
    });
    if (this.route.snapshot.queryParamMap.get('reason') === 'forbidden') {
      this.errorMessage = 'Sua conta está autenticada, mas não possui permissão de administrador.';
    }
  }

  async loginEmail() {
    if (this.loginForm.invalid) {
      this.loginForm.markAllAsTouched();
      return;
    }

    this.isSubmitting = true;
    this.errorMessage = '';

    try {
      const { email, password } = this.loginForm.value;
      if (email && password) {
        await this.authService.loginWithEmail(email, password);
        this.router.navigate(['/admin']);
      }
    } catch (err) {
      console.error(err);
      this.errorMessage = 'E-mail ou senha inválidos. Verifique suas credenciais.';
    } finally {
      this.isSubmitting = false;
    }
  }
}
