
import { ApplicationConfig, provideZoneChangeDetection, LOCALE_ID } from '@angular/core';
import { provideRouter, withInMemoryScrolling } from '@angular/router';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { provideClientHydration, withEventReplay } from '@angular/platform-browser';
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
import { environment } from '../environments/environment';
import { authInterceptor } from './interceptors/auth.interceptor';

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
            }
        }
    }
});

export const appConfig: ApplicationConfig = {
  providers: [
    { provide: LOCALE_ID, useValue: 'pt-BR' },
    provideZoneChangeDetection({ eventCoalescing: true }),
    provideClientHydration(withEventReplay()),
    provideRouter(routes, withInMemoryScrolling({ scrollPositionRestoration: 'top', anchorScrolling: 'enabled' })),
    provideHttpClient(withInterceptors([authInterceptor])),
    provideAnimationsAsync(),
    providePrimeNG({
        theme: {
            preset: MyPreset,
            options: {
                darkModeSelector: false
            }
        }
    }),
    provideFirebaseApp(() => initializeApp(environment.firebase)),
    provideFirestore(() => getFirestore()),
    provideAuth(() => getAuth()),
    provideStorage(() => getStorage()),
    provideAnalytics(() => getAnalytics()),
    ScreenTrackingService,
    UserTrackingService
  ]
};
