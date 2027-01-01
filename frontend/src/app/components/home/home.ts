import {
  Component,
  OnInit,
  OnDestroy,
  AfterViewInit,
  PLATFORM_ID,
  ElementRef,
  inject
} from '@angular/core';
import { RouterLink, ActivatedRoute } from '@angular/router';
import { CommonModule, isPlatformBrowser } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { SkeletonModule } from 'primeng/skeleton';
import { DialogModule } from 'primeng/dialog';
import { ButtonModule } from 'primeng/button';

import { articles } from './articles';
import { BlogService } from '../../services/blog.service';
import { Post } from '../../services/post.model';
import { MateriaisService, Material } from '../../services/materiais.service';
import { ArtigosService, Artigo } from '../../services/artigos.service';
import { ProjetosService, Projeto } from '../../services/projetos.service';
import { VideosService, Video } from '../../services/videos.service';
import { VideoCard } from '../video-card/video-card';
import { SeoService } from '../../services/seo.service';

interface Article {
  title: string;
  description: string;
  source: string;
  url: string;
}

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [
    RouterLink,
    CommonModule,
    ReactiveFormsModule,
    SkeletonModule,
    DialogModule,
    ButtonModule,
    VideoCard
  ],
  templateUrl: './home.html',
  styleUrls: ['./home.css']
})
export class Home implements OnInit, AfterViewInit, OnDestroy {
  private platformId = inject(PLATFORM_ID);
  private elementRef = inject(ElementRef);
  private blogService = inject(BlogService);
  private materiaisService = inject(MateriaisService);
  private artigosService = inject(ArtigosService);
  private projetosService = inject(ProjetosService);
  private videosService = inject(VideosService);
  private seoService = inject(SeoService);
  private route = inject(ActivatedRoute);
  private fb = inject(FormBuilder);
  private http = inject(HttpClient);

  private revealObserver?: IntersectionObserver;
  private toastTimer?: ReturnType<typeof setTimeout>;
  private copyTimer?: ReturnType<typeof setTimeout>;

  latestArticle!: Article;
  recentPosts: Post[] = [];
  recentMaterials: Material[] = [];
  recentArticles: Artigo[] = [];
  recentProjects: Projeto[] = [];
  recentVideos: Video[] = [];

  isLoadingPosts = true;
  isLoadingMaterials = true;
  isLoadingArticles = true;
  isLoadingProjects = true;
  isLoadingVideos = true;

  articlesError = false;
  materialsError = false;
  projectsError = false;

  selectedPublication = 'Todos';
  selectedArticle: Artigo | null = null;
  isArticleModalVisible = false;
  isCertificationsModalVisible = false;

  toastMessage = '';
  isToastVisible = false;
  emailCopied = false;

  readonly contactEmail = 'contato@mariaizabela.com.br';
  readonly subjectOptions = ['Editorial', 'Convite', 'Parceria', 'Outro'];
  selectedSubject = 'Editorial';
  isSubmittingContact = false;
  contactFeedback: { type: 'success' | 'error'; text: string } | null = null;

  contactForm: FormGroup = this.fb.group({
    nome: ['', [Validators.required, Validators.minLength(2)]],
    email: ['', [Validators.required, Validators.email]],
    mensagem: ['', [Validators.required, Validators.minLength(10)]]
  });

  lattesData = {
    nome: 'Maria Izabela Araújo',
    id: '5526357506410764',
    url: 'https://lattes.cnpq.br/5526357506410764',
    formacao: [
      {
        periodo: '2025',
        curso: 'Bacharelado em Jornalismo',
        instituicao: 'Centro Universitário Internacional Uninter (Bolsista)'
      },
      {
        periodo: '2022',
        curso: 'Bacharelado em Teologia',
        instituicao: 'Centro Universitário Internacional Uninter'
      }
    ],
    complementar: [
      { periodo: '2025', curso: 'Hebraico Bíblico e Cultura Judaica', carga: '50h' },
      { periodo: '2025', curso: 'Literatura Brasileira - Formação de Lei', carga: '5h' },
      { periodo: '2025', curso: 'Francês Básico', carga: '30h' },
      { periodo: '2025', curso: 'Língua Inglesa (Basic & Intermediate)', carga: '84h' },
      { periodo: '2025', curso: 'Desafios da Diversidade Religiosa', carga: '5h' },
      { periodo: '2025', curso: 'Historiadores e as Conexões', carga: '5h' },
      { periodo: '2025', curso: 'Como preparar artigos para publicação acadêmica', carga: '2h' },
      { periodo: '2025', curso: 'Mulheres na Teologia', carga: '2h' },
      { periodo: '2024', curso: 'Papel das Religiões no Espaço Público', carga: '5h' }
    ],
    resumo:
      'Sólida formação acadêmica com dupla graduação em Teologia (2022) e Jornalismo (2025). Experiência principal em Teologia, com aprofundamento em Linguagens, Cultura e Temas Sociais. Comprometida em conectar Humanidades com inovações do mercado.'
  };

  featuredProject = {
    title:
      'FÉ SOB FOGO: UMA ANÁLISE TEOLÓGICA E GEOPOLÍTICA DA PERSEGUIÇÃO AOS CRISTÃOS E O DEVER DE INTERVENÇÃO DOS PAÍSES LIVRES',
    description:
      'Este trabalho aborda tanto o desafio da perseguição a cristãos na China quanto em outros países ao redor do mundo, trazendo tanto análises sobre os motivos quanto possíveis soluções para tais ocorrências.',
    link: '/projeto-tcc'
  };

  get publicationFilters(): string[] {
    const locals = Array.from(
      new Set(
        this.recentArticles
          .map((a) => a.local_publicacao?.trim())
          .filter((v): v is string => Boolean(v))
      )
    );
    return ['Todos', ...locals];
  }

  get filteredArticles(): Artigo[] {
    if (this.selectedPublication === 'Todos') {
      return this.recentArticles;
    }
    return this.recentArticles.filter(
      (a) => a.local_publicacao?.trim() === this.selectedPublication
    );
  }

  get heroLatestArticle(): Artigo | null {
    return this.recentArticles.length > 0 ? this.recentArticles[0] : null;
  }

  ngOnInit(): void {
    this.seoService.updateSeo({
      title: 'Maria Izabela | Início',
      description:
        'Explore o portfólio de Maria Izabela. Soluções em comunicação digital, jornalismo ético e projetos multi-disciplinares.',
      keywords: 'comunicação, jornalismo, marketing, portfólio, maria izabela',
      url: '/'
    });

    if (articles.length > 0) {
      this.latestArticle = articles[articles.length - 1];
    }

    this.loadPosts();
    this.loadMaterials();
    this.loadArticles();
    this.loadProjects();
    this.loadVideos();
  }

  ngAfterViewInit(): void {
    if (!isPlatformBrowser(this.platformId)) {
      return;
    }

    if (!this.route.snapshot.fragment) {
      window.scrollTo({ top: 0, left: 0, behavior: 'instant' as ScrollBehavior });
    }

    this.initScrollReveal();
  }

  ngOnDestroy(): void {
    this.revealObserver?.disconnect();
    if (this.toastTimer) {
      clearTimeout(this.toastTimer);
    }
    if (this.copyTimer) {
      clearTimeout(this.copyTimer);
    }
  }

  loadPosts(): void {
    this.isLoadingPosts = true;
    this.blogService.getPosts().subscribe({
      next: (posts: Post[]) => {
        if (posts.length > 0) {
          this.recentPosts = posts.slice(0, 2);
        }
        this.isLoadingPosts = false;
      },
      error: () => {
        this.isLoadingPosts = false;
      }
    });
  }

  loadMaterials(): void {
    this.isLoadingMaterials = true;
    this.materialsError = false;
    this.materiaisService.getMateriais().subscribe({
      next: (materials: Material[]) => {
        this.recentMaterials = materials.slice(0, 3);
        this.isLoadingMaterials = false;
      },
      error: () => {
        this.materialsError = true;
        this.isLoadingMaterials = false;
      }
    });
  }

  loadArticles(): void {
    this.isLoadingArticles = true;
    this.articlesError = false;
    this.artigosService.getArtigos().subscribe({
      next: (artigos: Artigo[]) => {
        this.recentArticles = artigos.slice(0, 4);
        this.isLoadingArticles = false;
      },
      error: () => {
        this.articlesError = true;
        this.isLoadingArticles = false;
      }
    });
  }

  loadProjects(): void {
    this.isLoadingProjects = true;
    this.projectsError = false;
    this.projetosService.getProjetos().subscribe({
      next: (projetos: Projeto[]) => {
        this.recentProjects = projetos.slice(0, 3);
        if (this.recentProjects.length > 0) {
          const latest = this.recentProjects[0];
          this.featuredProject = {
            title: latest.titulo,
            description: latest.descricao,
            link: latest.slug ? `/projetos/${latest.slug}` : '/projetos'
          };
        }
        this.isLoadingProjects = false;
      },
      error: () => {
        this.projectsError = true;
        this.isLoadingProjects = false;
      }
    });
  }

  loadVideos(): void {
    this.isLoadingVideos = true;
    this.videosService.getVideos({ limit: 4, priorizar_destaque: true }).subscribe({
      next: (videos: Video[]) => {
        this.recentVideos = videos;
        this.isLoadingVideos = false;
      },
      error: () => {
        this.isLoadingVideos = false;
      }
    });
  }

  selectPublication(pub: string): void {
    this.selectedPublication = pub;
  }

  calculateReadTime(content?: string): string {
    if (!content) {
      return '2 min';
    }
    const text = content.replace(/<[^>]*>/g, ' ').trim();
    const words = text ? text.split(/\s+/).length : 0;
    const minutes = Math.max(1, Math.ceil(words / 200));
    return `${minutes} min`;
  }

  openArticleModal(article: Artigo): void {
    this.selectedArticle = article;
    this.isArticleModalVisible = true;
  }

  closeArticleModal(): void {
    this.isArticleModalVisible = false;
  }

  showCertifications(): void {
    this.isCertificationsModalVisible = true;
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
        this.showToast('E-mail copiado para a área de transferência');
        if (this.copyTimer) {
          clearTimeout(this.copyTimer);
        }
        this.copyTimer = setTimeout(() => {
          this.emailCopied = false;
        }, 2500);
        return;
      }
    } catch {
      // Fallback below
    }

    this.showToast(`E-mail: ${this.contactEmail}`);
  }

  showToast(message: string): void {
    this.toastMessage = message;
    this.isToastVisible = true;
    if (this.toastTimer) {
      clearTimeout(this.toastTimer);
    }
    this.toastTimer = setTimeout(() => {
      this.isToastVisible = false;
    }, 3200);
  }

  onSubmitContact(): void {
    if (this.contactForm.invalid) {
      this.contactForm.markAllAsTouched();
      this.contactFeedback = {
        type: 'error',
        text: 'Por favor, preencha seu nome, e-mail válido e mensagem (mínimo 10 caracteres).'
      };
      return;
    }

    this.isSubmittingContact = true;
    this.contactFeedback = null;

    const { nome, email, mensagem } = this.contactForm.value;
    const payload = {
      nome,
      email,
      mensagem: `[${this.selectedSubject}] ${mensagem}`
    };

    this.http.post('https://formspree.io/f/mwpnpgrg', payload).subscribe({
      next: () => {
        this.isSubmittingContact = false;
        this.contactFeedback = {
          type: 'success',
          text: `Obrigada, ${nome}! Sua mensagem sobre "${this.selectedSubject}" foi enviada.`
        };
        this.contactForm.reset();
      },
      error: () => {
        this.isSubmittingContact = false;
        this.contactFeedback = {
          type: 'error',
          text: 'Não foi possível enviar no momento. Tente copiar o e-mail direto ao lado.'
        };
      }
    });
  }

  private initScrollReveal(): void {
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const elements: HTMLElement[] = Array.from(
      this.elementRef.nativeElement.querySelectorAll('.reveal')
    );

    if (prefersReducedMotion || typeof IntersectionObserver === 'undefined') {
      elements.forEach((el) => el.classList.add('visible'));
      return;
    }

    this.revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            this.revealObserver?.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );

    elements.forEach((el) => this.revealObserver?.observe(el));
  }
}
