# MARK: - Imports & Dependencies
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Artigo


class TestLivenessEndpoint(SimpleTestCase):
    def test_livez_returns_200_and_ok_payload(self):
        response = self.client.get('/livez')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), {"status": "ok"})


class TestReadinessEndpoint(SimpleTestCase):
    @patch('config.urls.connections')
    def test_readyz_returns_503_when_database_is_unavailable(self, connections):
        connections.__getitem__.return_value.ensure_connection.side_effect = Exception('offline')

        response = self.client.get('/readyz')

        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertEqual(response.json(), {"status": "not_ready"})

    @patch('config.urls.connections')
    def test_readyz_returns_200_when_database_is_available(self, connections):
        response = self.client.get('/readyz')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), {"status": "ok"})


# MARK: - Model Unit Tests
class TestArtigoModel(APITestCase):
    """Testes unitários para o modelo Artigo e geração automática de slugs."""

    def test_geracao_automatica_de_slug(self):
        """Valida se o slug é criado automaticamente a partir do título."""
        # Arrange & Act
        artigo = Artigo.objects.create(  # ty: ignore[missing-attribute]
            titulo="Jornalismo Investigativo no Brasil",
            conteudo="Análise aprofundada sobre as coberturas investigativas...",
            data_publicacao=timezone.now(),
            local_publicacao="Revista de Jornalismo"
        )

        # Assert
        self.assertEqual(artigo.slug, "jornalismo-investigativo-no-brasil")
        self.assertEqual(str(artigo), "Jornalismo Investigativo no Brasil")

    def test_desduplicacao_de_slugs_colidentes(self):
        """Garante que artigos com o mesmo título recebam sufixos numéricos incrementais."""
        # Arrange & Act
        artigo1 = Artigo.objects.create(  # ty: ignore[missing-attribute]
            titulo="Ética na Mídia",
            conteudo="Primeiro artigo...",
            data_publicacao=timezone.now(),
            local_publicacao="Blog Oficial"
        )
        artigo2 = Artigo.objects.create(  # ty: ignore[missing-attribute]
            titulo="Ética na Mídia",
            conteudo="Segundo artigo com mesmo título...",
            data_publicacao=timezone.now(),
            local_publicacao="Portal de Notícias"
        )

        # Assert
        self.assertEqual(artigo1.slug, "etica-na-midia")
        self.assertEqual(artigo2.slug, "etica-na-midia-1")

    def test_truncamento_de_slug_longo_com_colisao(self):
        """Garante que slugs longos nunca ultrapassem max_length (50) mesmo com sufixo."""
        titulo_longo = "A" * 80
        a1 = Artigo.objects.create(  # ty: ignore[missing-attribute]
            titulo=titulo_longo,
            conteudo="Primeiro artigo longo.",
            data_publicacao=timezone.now(),
            local_publicacao="Portal",
        )
        a2 = Artigo.objects.create(  # ty: ignore[missing-attribute]
            titulo=titulo_longo,
            conteudo="Segundo artigo longo.",
            data_publicacao=timezone.now(),
            local_publicacao="Portal",
        )
        self.assertLessEqual(len(a1.slug), 50)
        self.assertLessEqual(len(a2.slug), 50)
        self.assertNotEqual(a1.slug, a2.slug)
        self.assertTrue(a2.slug.endswith("-1"))

# MARK: - API Integration Tests
class TestArtigoAPI(APITestCase):
    """Testes de integração para os endpoints REST de Artigos."""

    def setUp(self):
        # Arrange
        self.user = User.objects.create_user(
            username="jornalista_admin",
            email="admin@exemplo.com",
            is_staff=True,
        )
        self.artigo = Artigo.objects.create(  # ty: ignore[missing-attribute]
            titulo="Reportagem Especial de Domingo",
            subtitulo="Bastidores da notícia",
            conteudo="Texto completo da reportagem...",
            data_publicacao=timezone.now(),
            local_publicacao="Jornal Diário",
            link_externo="https://exemplo.com/reportagem"
        )
        self.list_url = reverse('artigo-list')
        self.detail_url = reverse('artigo-detail', kwargs={'slug': self.artigo.slug})

    def test_listar_artigos_publico_retorna_200(self):
        """Garante que qualquer leitor consiga listar os artigos publicados."""
        # Act
        response = self.client.get(self.list_url)

        # Assert
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['slug'], self.artigo.slug)

    def test_obter_detalhe_artigo_por_slug_retorna_200(self):
        """Garante que a rota de detalhe retorne todos os campos do artigo."""
        # Act
        response = self.client.get(self.detail_url)

        # Assert
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['titulo'], "Reportagem Especial de Domingo")
        self.assertEqual(response.data['local_publicacao'], "Jornal Diário")

    def test_criar_artigo_sem_autenticacao_retorna_401_ou_403(self):
        """Garante que criação de artigos exija autenticação ativa."""
        # Arrange
        payload = {
            "titulo": "Novo Artigo Não Autorizado",
            "conteudo": "Tentativa de escrita pública.",
            "data_publicacao": timezone.now().isoformat(),
            "local_publicacao": "Site Fictício"
        }

        # Act
        response = self.client.post(self.list_url, payload)

        # Assert
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

    def test_criar_artigo_autenticado_retorna_201(self):
        """Garante que usuários autenticados consigam cadastrar novos artigos."""
        # Arrange
        self.client.force_authenticate(user=self.user)  # ty: ignore[missing-attribute]
        payload = {
            "titulo": "Novo Artigo Autorizado",
            "conteudo": "Artigo cadastrado com sucesso pela redação.",
            "data_publicacao": timezone.now().isoformat(),
            "local_publicacao": "Revista Acadêmica"
        }

        # Act
        response = self.client.post(self.list_url, payload)

        # Assert
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['slug'], "novo-artigo-autorizado")
