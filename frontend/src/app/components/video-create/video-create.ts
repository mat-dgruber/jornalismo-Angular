import { ChangeDetectionStrategy, Component, OnInit, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { Subject, catchError, of, switchMap, tap } from 'rxjs';
import { DatePickerModule } from 'primeng/datepicker';
import { CheckboxModule } from 'primeng/checkbox';
import { SelectModule } from 'primeng/select';
import {
  Video,
  VideoFormato,
  VideoPlataforma,
  VideosService,
} from '../../services/videos.service';
import { VideoCard } from '../video-card/video-card';

@Component({
  selector: 'app-video-create',
  imports: [
    CommonModule,
    FormsModule,
    RouterModule,
    DatePickerModule,
    CheckboxModule,
    SelectModule,
    VideoCard,
  ],
  templateUrl: './video-create.html',
  styleUrl: './video-create.css',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class VideoCreate implements OnInit {
  private readonly videosService = inject(VideosService);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly previewTrigger$ = new Subject<string>();

  readonly formatoOptions = [
    { label: 'Horizontal (16:9)', value: 'horizontal' as VideoFormato },
    { label: 'Vertical (Short / Reel)', value: 'vertical' as VideoFormato },
  ];

  readonly isEditMode = signal(false);
  readonly currentSlug = signal<string | null>(null);
  readonly loadingInitial = signal(false);
  readonly fetchingPreview = signal(false);
  readonly saving = signal(false);
  readonly previewNotice = signal<string | null>(null);
  readonly errorMessage = signal<string | null>(null);

  readonly urlVideo = signal('');
  readonly titulo = signal('');
  readonly plataforma = signal<VideoPlataforma>('youtube');
  readonly formato = signal<VideoFormato>('horizontal');
  readonly thumbnailUrl = signal<string | null>(null);
  readonly existingImageUrl = signal<string | null>(null);
  readonly canalVeiculo = signal('');
  readonly dataAparicao = signal<Date>(new Date());
  readonly destaque = signal(true);
  readonly removerImagem = signal(false);
  readonly selectedFile = signal<File | null>(null);
  readonly localPreviewUrl = signal<string | null>(null);

  readonly formattedDate = computed(() => this.toIsoDate(this.dataAparicao()));

  readonly previewVideo = computed<Video>(() => ({
    titulo: this.titulo() || 'Título do vídeo aparecerá aqui',
    descricao: '',
    url_video: this.urlVideo() || 'https://www.youtube.com',
    plataforma: this.plataforma(),
    formato: this.formato(),
    capa_url: this.localPreviewUrl() || (this.removerImagem() ? null : this.existingImageUrl()) || this.thumbnailUrl(),
    canal_veiculo: this.canalVeiculo(),
    data_aparicao: this.formattedDate(),
    destaque: this.destaque(),
  }));

  constructor() {
    this.previewTrigger$
      .pipe(
        tap(() => {
          this.fetchingPreview.set(true);
          this.previewNotice.set(null);
          this.errorMessage.set(null);
        }),
        switchMap((url) =>
          this.videosService.previewMetadata(url).pipe(
            catchError((err) => {
              const detail =
                err?.error?.errors?.[0]?.message ||
                err?.error?.url?.[0] ||
                'URL inválida ou plataforma não suportada.';
              this.errorMessage.set(detail);
              return of(null);
            })
          )
        )
      )
      .subscribe((preview) => {
        this.fetchingPreview.set(false);
        if (!preview) return;

        this.urlVideo.set(preview.url_normalizada);
        this.plataforma.set(preview.plataforma);
        this.formato.set(preview.formato);
        if (preview.titulo) {
          this.titulo.set(preview.titulo);
        }
        if (preview.canal_veiculo) {
          this.canalVeiculo.set(preview.canal_veiculo);
        }
        if (preview.plataforma === 'youtube') {
          this.thumbnailUrl.set(preview.thumbnail_url);
        } else {
          this.thumbnailUrl.set(null);
        }
        if (preview.aviso) {
          this.previewNotice.set(preview.aviso);
        }
      });
  }

  ngOnInit(): void {
    const slug = this.route.snapshot.paramMap.get('slug');
    if (slug) {
      this.isEditMode.set(true);
      this.currentSlug.set(slug);
      this.loadExisting(slug);
    }
  }

  private formatLocalDate(date: Date): string {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
  }

  private toIsoDate(value: Date | null): string {
    if (!(value instanceof Date) || Number.isNaN(value.getTime())) {
      return this.formatLocalDate(new Date());
    }
    return this.formatLocalDate(value);
  }

  private parseLocalDate(isoDate: string | null | undefined): Date {
    if (!isoDate) return new Date();
    const [year, month, day] = isoDate.slice(0, 10).split('-').map(Number);
    if (!year || !month || !day) return new Date();
    return new Date(year, month - 1, day);
  }

  private loadExisting(slug: string): void {
    this.loadingInitial.set(true);
    this.videosService.getVideo(slug).subscribe({
      next: (video) => {
        this.urlVideo.set(video.url_video);
        this.titulo.set(video.titulo);
        this.plataforma.set(video.plataforma);
        this.formato.set(video.formato);
        this.thumbnailUrl.set(video.thumbnail_url || null);
        this.existingImageUrl.set(video.imagem || (video.plataforma === 'instagram' ? video.capa_url || null : null));
        this.canalVeiculo.set(video.canal_veiculo || '');
        this.dataAparicao.set(this.parseLocalDate(video.data_aparicao));
        this.destaque.set(video.destaque);
        this.loadingInitial.set(false);
      },
      error: () => {
        this.errorMessage.set('Não foi possível carregar o vídeo para edição.');
        this.loadingInitial.set(false);
      },
    });
  }

  fetchPreview(): void {
    const url = this.urlVideo().trim();
    if (!url) {
      this.errorMessage.set('Cole o link do vídeo antes de buscar os dados.');
      return;
    }
    this.previewTrigger$.next(url);
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0] || null;
    this.selectedFile.set(file);
    this.removerImagem.set(false);

    if (file) {
      const reader = new FileReader();
      reader.onload = () => this.localPreviewUrl.set(String(reader.result));
      reader.readAsDataURL(file);
    } else {
      this.localPreviewUrl.set(null);
    }
  }

  toggleRemoveImage(): void {
    this.selectedFile.set(null);
    this.localPreviewUrl.set(null);
    this.removerImagem.set(true);
  }

  onSubmit(): void {
    if (this.saving()) return;
    const dateValue = this.dataAparicao();
    if (
      !this.urlVideo().trim() ||
      !this.titulo().trim() ||
      !(dateValue instanceof Date) ||
      Number.isNaN(dateValue.getTime())
    ) {
      this.errorMessage.set('Preencha link, título e uma data da aparição válida.');
      return;
    }

    const formData = new FormData();
    formData.append('url_video', this.urlVideo().trim());
    formData.append('titulo', this.titulo().trim());
    if (!this.isEditMode()) {
      formData.append('descricao', '');
      formData.append('papel', '');
    }
    formData.append('plataforma', this.plataforma());
    formData.append('formato', this.formato());
    formData.append('canal_veiculo', this.canalVeiculo().trim());
    formData.append('data_aparicao', this.formatLocalDate(dateValue));
    formData.append('destaque', String(this.destaque()));

    if (this.plataforma() === 'youtube' && this.thumbnailUrl()) {
      formData.append('thumbnail_url', this.thumbnailUrl()!);
    }

    const file = this.selectedFile();
    if (file) {
      formData.append('imagem', file);
    } else if (this.removerImagem()) {
      formData.append('remover_imagem', 'true');
    }

    this.saving.set(true);
    this.errorMessage.set(null);

    const request$ = this.isEditMode() && this.currentSlug()
      ? this.videosService.updateVideo(this.currentSlug()!, formData)
      : this.videosService.createVideo(formData);

    request$.subscribe({
      next: () => {
        this.saving.set(false);
        this.router.navigate(['/admin/videos']);
      },
      error: (err) => {
        this.saving.set(false);
        const firstError = err?.error?.errors?.[0]?.message;
        this.errorMessage.set(firstError || 'Não foi possível salvar o vídeo. Verifique os campos.');
      },
    });
  }
}
