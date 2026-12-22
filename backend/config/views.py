from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


class AuthMeView(APIView):
    """Retorna os dados mínimos da sessão autenticada e o papel admin efetivo."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response(
            {
                "uid": user.username,
                "email": user.email,
                "is_admin": bool(user.is_staff),
            }
        )
