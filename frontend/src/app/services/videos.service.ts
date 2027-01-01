import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export type VideoPlataforma = 'youtube' | 'instagram';
export type VideoFormato = 'horizontal' | 'vertical';

export interface Video {
  id?: number;
  titulo: string;
  descricao: string;
  url_video: string;
  plataforma: VideoPlataforma;
  formato: VideoFormato;
  thumbnail_url?: string | null;
  imagem?: string | null;
  capa_url?: string | null;
  canal_veiculo?: string;
  papel?: string;
  data_aparicao: string;
  destaque: boolean;
  slug?: string;
  created_at?: string;
  updated_at?: string;
  aviso_capa?: string | null;
}

export interface VideoPreviewResponse {
  url_normalizada: string;
  plataforma: VideoPlataforma;
  formato: VideoFormato;
  titulo: string | null;
  thumbnail_url: string | null;
  canal_veiculo: string | null;
  capa_baixada_automaticamente: boolean;
  aviso: string | null;
}

export interface VideoFilterParams {
  plataforma?: VideoPlataforma | '';
  papel?: string;
  destaque?: boolean;
  priorizar_destaque?: boolean;
  limit?: number;
}

@Injectable({
  providedIn: 'root',
})
export class VideosService {
  private http = inject(HttpClient);
  private apiUrl = `${environment.apiUrl}/api/videos/`;

  getVideos(filters?: VideoFilterParams): Observable<Video[]> {
    let params = new HttpParams();
    if (filters?.plataforma) {
      params = params.set('plataforma', filters.plataforma);
    }
    if (filters?.papel) {
      params = params.set('papel', filters.papel);
    }
    if (filters?.destaque) {
      params = params.set('destaque', 'true');
    }
    if (filters?.priorizar_destaque) {
      params = params.set('priorizar_destaque', 'true');
    }
    if (filters?.limit) {
      params = params.set('limit', String(filters.limit));
    }
    return this.http.get<Video[]>(this.apiUrl, { params });
  }

  getVideo(slug: string): Observable<Video> {
    return this.http.get<Video>(`${this.apiUrl}${slug}/`);
  }

  previewMetadata(url: string): Observable<VideoPreviewResponse> {
    return this.http.post<VideoPreviewResponse>(`${this.apiUrl}preview-metadata/`, { url });
  }

  createVideo(payload: FormData): Observable<Video> {
    return this.http.post<Video>(this.apiUrl, payload);
  }

  updateVideo(slug: string, payload: FormData): Observable<Video> {
    return this.http.patch<Video>(`${this.apiUrl}${slug}/`, payload);
  }

  deleteVideo(slug: string): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}${slug}/`);
  }
}
