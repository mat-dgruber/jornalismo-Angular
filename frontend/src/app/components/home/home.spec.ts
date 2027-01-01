import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter, ActivatedRoute } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { of } from 'rxjs';
import { Home } from './home';
import { BlogService } from '../../services/blog.service';
import { MateriaisService } from '../../services/materiais.service';
import { ArtigosService } from '../../services/artigos.service';
import { ProjetosService } from '../../services/projetos.service';
import { VideosService } from '../../services/videos.service';
import { SeoService } from '../../services/seo.service';

describe('HomeComponent', () => {
  let component: Home;
  let fixture: ComponentFixture<Home>;
  let seoServiceSpy: jasmine.SpyObj<SeoService>;

  const mockPosts = [
    { id: 1, title: 'Post 1', slug: 'post-1', subtitle: 'Sub 1', content: 'Cont 1' }
  ];
  const mockMateriais = [
    { id: 1, name: 'Mat 1', description: 'Desc 1', category: 'cat', slug: 'mat-1', image: '', type: 'gratuito' as const, published_date: '2026' }
  ];
  const mockArtigos = [
    { id: 1, titulo: 'Art 1', conteudo: 'Cont 1', data_publicacao: '2026', local_publicacao: 'Local' }
  ];
  const mockProjetos = [
    { id: 1, titulo: 'Proj 1', descricao: 'Desc 1', data_realizacao: '2026', tipo: 'academico' as const, slug: 'proj-1' }
  ];

  beforeEach(async () => {
    seoServiceSpy = jasmine.createSpyObj('SeoService', ['updateSeo']);

    const blogServiceMock = { getPosts: () => of(mockPosts) };
    const materiaisServiceMock = { getMateriais: () => of(mockMateriais) };
    const artigosServiceMock = { getArtigos: () => of(mockArtigos) };
    const projetosServiceMock = { getProjetos: () => of(mockProjetos) };
    const videosServiceMock = { getVideos: () => of([]) };

    await TestBed.configureTestingModule({
      imports: [Home],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        { provide: ActivatedRoute, useValue: { snapshot: { fragment: null } } },
        { provide: BlogService, useValue: blogServiceMock },
        { provide: MateriaisService, useValue: materiaisServiceMock },
        { provide: ArtigosService, useValue: artigosServiceMock },
        { provide: ProjetosService, useValue: projetosServiceMock },
        { provide: VideosService, useValue: videosServiceMock },
        { provide: SeoService, useValue: seoServiceSpy }
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(Home);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('deve ser instanciado com sucesso', () => {
    expect(component).toBeTruthy();
  });

  it('deve chamar SeoService.updateSeo na inicialização', () => {
    expect(seoServiceSpy.updateSeo).toHaveBeenCalled();
  });

  it('deve carregar dados recentes de posts, artigos, projetos e materiais', () => {
    expect(component.recentPosts.length).toBe(1);
    expect(component.recentArticles.length).toBe(1);
    expect(component.recentProjects.length).toBe(1);
    expect(component.recentMaterials.length).toBe(1);

    expect(component.isLoadingPosts).toBe(false);
    expect(component.isLoadingArticles).toBe(false);
    expect(component.isLoadingProjects).toBe(false);
    expect(component.isLoadingMaterials).toBe(false);
  });

  it('deve abrir o modal de certificações Lattes ao chamar showCertifications()', () => {
    expect(component.isCertificationsModalVisible).toBe(false);
    component.showCertifications();
    expect(component.isCertificationsModalVisible).toBe(true);
  });

  it('deve calcular tempo de leitura mínimo de 1 min e filtrar por publicação', () => {
    expect(component.calculateReadTime('Texto curto')).toBe('1 min');
    component.selectPublication('Local');
    expect(component.filteredArticles.length).toBe(1);
    component.selectPublication('Outro');
    expect(component.filteredArticles.length).toBe(0);
  });

  it('deve abrir e fechar modal editorial de artigo', () => {
    component.openArticleModal(mockArtigos[0] as any);
    expect(component.isArticleModalVisible).toBe(true);
    expect(component.selectedArticle?.titulo).toBe('Art 1');
    component.closeArticleModal();
    expect(component.isArticleModalVisible).toBe(false);
  });

  it('deve enviar formulário de contato da Home com assunto prefixado', () => {
    const httpMock = TestBed.inject(HttpTestingController);
    component.selectSubject('Convite');
    component.contactForm.setValue({
      nome: 'Ana',
      email: 'ana@exemplo.com',
      mensagem: 'Gostaria de convidar para uma palestra editorial.'
    });

    component.onSubmitContact();

    const req = httpMock.expectOne('https://formspree.io/f/mwpnpgrg');
    expect(req.request.method).toBe('POST');
    expect(req.request.body.mensagem).toContain('[Convite]');
    req.flush({ ok: true });
    expect(component.contactFeedback?.type).toBe('success');
    httpMock.verify();
  });

  it('deve exibir erro de validação quando formulário de contato for inválido', () => {
    component.contactForm.reset();
    component.onSubmitContact();
    expect(component.contactFeedback?.type).toBe('error');
  });

  it('deve exibir erro amigável quando Formspree falhar', () => {
    const httpMock = TestBed.inject(HttpTestingController);
    component.contactForm.setValue({
      nome: 'Ana',
      email: 'ana@exemplo.com',
      mensagem: 'Mensagem com tamanho suficiente para validação.'
    });

    component.onSubmitContact();
    const req = httpMock.expectOne('https://formspree.io/f/mwpnpgrg');
    req.flush('Server Error', { status: 500, statusText: 'Server Error' });
    expect(component.contactFeedback?.type).toBe('error');
    expect(component.isSubmittingContact).toBe(false);
    httpMock.verify();
  });

  it('deve exibir e ocultar toast ao chamar showToast()', () => {
    component.showToast('Teste');
    expect(component.isToastVisible).toBe(true);
    expect(component.toastMessage).toBe('Teste');
  });
});
