
import { ApplicationConfig, provideZoneChangeDetection, LOCALE_ID } from '@angular/core';
import { provideRouter, withInMemoryScrolling } from '@angular/router';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { provideClientHydration } from '@angular/platform-browser';
import { registerLocaleData } from '@angular/common';
import localePt from '@angular/common/locales/pt';

registerLocaleData(localePt);
import { provideFirebaseApp, initializeApp } from '@angular/fire/app';
import { getFirestore, provideFirestore } from '@angular/fire/firestore';
import { getAuth, provideAuth } from '@angular/fire/auth';
import { getStorage, provideStorage } from '@angular/fire/storage';
import { getAnalytics, provideAnalytics, ScreenTrackingService, UserTrackingService } from '@angular/fire/analytics';

import { routes } from './app.routes';
import { provideAnimationsAsync } from '@angular/platform-browser/animations/async';
import { providePrimeNG } from 'primeng/config';
import Lara from '@primeuix/themes/lara';
import { definePreset } from '@primeuix/themes';
import { MessageService } from 'primeng/api';
import { environment } from '../environments/environment';
import { authInterceptor } from './interceptors/auth.interceptor';
import { resilienceInterceptor } from './interceptors/resilience.interceptor';

const MyPreset = definePreset(Lara, {
    semantic: {
        primary: {
            50: '#FAF7FA',
            100: '#F3ECF4',
            200: '#E9D5EC',
            300: '#D9C2DD',
            400: '#9B7F98',
            500: '#6B4E68',
            600: '#463144',
            700: '#352433',
            800: '#2A1D29',
            900: '#231922',
            950: '#1D1620'
        },
        colorScheme: {
            light: {
                surface: {
                    0: '#ffffff',
                    50: '#FAF7FA',
                    100: '#F3ECF4',
                    200: '#E9D5EC',
                    300: '#D9C2DD',
                    400: '#9B7F98',
                    500: '#625360',
                    600: '#463144',
                    700: '#352433',
                    800: '#231922',
                    900: '#1D1620',
                    950: '#140F16'
                }
            },
            dark: {
                surface: {
                    0: '#120E14',
                    50: '#18121B',
                    100: '#211925',
                    200: '#2D2232',
                    300: '#3D2F44',
                    400: '#64526B',
                    500: '#9B89A1',
                    600: '#C4B6C9',
                    700: '#DDD2E1',
                    800: '#EDE6F0',
                    900: '#F6F2F8',
                    950: '#FFFFFF'
                }
            }
        }
    }
});

export const appConfig: ApplicationConfig = {
  providers: [
    { provide: LOCALE_ID, useValue: 'pt-BR' },
    provideZoneChangeDetection({ eventCoalescing: true }),
    provideClientHydration(),
    provideRouter(routes, withInMemoryScrolling({ scrollPositionRestoration: 'top', anchorScrolling: 'enabled' })),
    provideHttpClient(withInterceptors([authInterceptor, resilienceInterceptor])),
    provideAnimationsAsync(),
    providePrimeNG({
        theme: {
            preset: MyPreset,
            options: {
                darkModeSelector: '[data-theme="dark"]'
            }
        }
    }),
    provideFirebaseApp(() => initializeApp(environment.firebase)),
    provideFirestore(() => getFirestore()),
    provideAuth(() => getAuth()),
    provideStorage(() => getStorage()),
    provideAnalytics(() => getAnalytics()),
    ScreenTrackingService,
    UserTrackingService,
    MessageService
  ]
};
