"""Tests for the aa_eveonline_sde_admin_page views."""

# Standard Library
from http import HTTPStatus

# Django
from django.urls import reverse
from django.utils import timezone

# Alliance Auth
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# EVE Online SDE
from eve_sde.models import EveSDE, EveSDESection

# Alliance Auth EVE Online SDE Admin Page
from aa_eveonline_sde_admin_page.tests import random_id


class TestIndex(NoSocketsTestCase):
    """
    Tests for the index view of the aa_eveonline_sde_admin_page app.
    """

    def setUp(self) -> None:
        """
        Set up users and categories

        :return:
        :rtype:
        """

        super().setUp()

        user_with_access = AuthUtils.create_user(
            username="Jean-Luc Picard",
            disconnect_signals=True,
        )
        AuthUtils.add_main_character_2(
            user=user_with_access,
            name="Jean-Luc Picard",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
            disconnect_signals=True,
        )
        permission = AuthUtils.get_permission_by_name(
            perm="eve_sde.admin_access",
        )
        self.user_with_access = AuthUtils.add_permissions_to_user(
            perms=[permission],
            user=user_with_access,
        )
        self.user_without_access = AuthUtils.create_user(
            username="Wesley Crusher",
            disconnect_signals=True,
        )
        AuthUtils.add_main_character_2(
            user=self.user_without_access,
            name="Wesley Crusher",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
            disconnect_signals=True,
        )

        # create the singleton global settings
        EveSDE.objects.create(build_number=42, release_date=timezone.now())

        # create a sample section to be listed in the view
        EveSDESection.objects.create(
            sde_section="Test Section",
            build_number=42,
            last_update=timezone.now(),
            total_lines=100,
            total_rows=10,
        )

    def test_index_requires_login(self) -> None:
        """
        Unauthenticated users are redirected when accessing the index.

        :return:
        """

        response = self.client.get(
            path=reverse(viewname="aa_eveonline_sde_admin_page:index")
        )

        self.assertEqual(first=response.status_code, second=HTTPStatus.FOUND)

    def test_index_requires_admin_permission(self) -> None:
        """
        Logged in users without the eve_sde.admin_access permission are redirected.

        :return:
        """

        self.assertFalse(
            expr=self.user_without_access.has_perm(
                perm="eve_sde.admin_access",
            )
        )
        self.client.force_login(user=self.user_without_access)

        response = self.client.get(
            path=reverse(viewname="aa_eveonline_sde_admin_page:index")
        )
        self.assertEqual(first=response.status_code, second=HTTPStatus.FORBIDDEN)

    def test_index_renders_with_global_and_sections_for_permitted_user(self) -> None:
        """
        A user with the eve_sde.admin_access permission sees the page with context.

        :return:
        """

        self.assertTrue(
            expr=self.user_with_access.has_perm(
                perm="eve_sde.admin_access",
            )
        )
        self.client.force_login(user=self.user_with_access)

        response = self.client.get(
            path=reverse(viewname="aa_eveonline_sde_admin_page:index")
        )
        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertTemplateUsed(
            response=response,
            template_name="aa_eveonline_sde_admin_page/index.html",
        )

        # context contains the singleton global and the sections queryset
        self.assertIn(member="global", container=response.context)
        self.assertIn(member="sections", container=response.context)

        global_obj = response.context["global"]
        sections = list(response.context["sections"])

        self.assertIsInstance(obj=global_obj, cls=EveSDE)
        self.assertGreaterEqual(a=len(sections), b=1)
        self.assertEqual(
            first=sections[0].sde_section,
            second="Test Section",
        )
