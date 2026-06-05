from unittest.mock import patch
from app.schemas.vocal_query import Audience, MissingResourceRequest, VocalSearchRequest
from app.services.rag import generate_rag_response


# def test_notify_demand_admin():
#     with patch("app.services.rag.search_vocaux") as mock_search:
#         mock_search.return_value = []
#         with patch("app.services.rag.structure_missing_request") as mock_structure:
#             mock_structure.return_value = MissingResourceRequest(
#                 original_question="Que faire si mon enfant est victime de cyberharcèlement ?",
#                 audience=Audience.enfant,
#                 user_need="information",
#             )
#             with patch("app.services.rag.notify_admin") as mock_notify_admin:
#                 request = VocalSearchRequest(
#                     question="Que faire si mon enfant est victime de cyberharcèlement ?",
#                     audience=Audience.enfant,
#                 )
#                 generate_rag_response(request, db=None)
#                 mock_notify_admin.assert_called_once()
