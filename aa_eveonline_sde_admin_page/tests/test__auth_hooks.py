# Standard Library
from http import HTTPStatus

# Django
from django.urls import reverse

# Alliance Auth
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# Alliance Auth EVE Online SDE Admin Page
from aa_eveonline_sde_admin_page.tests import random_id


class TestESDEMenuItemRender(NoSocketsTestCase):
    """
    Test the app hook into allianceauth
    """

    def setUp(self) -> None:
        """
        Set up groups and users
        """

        super().setUp()

        # User can access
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

        # User cannot access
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

        self.html_menu = f"""
            <li class="d-flex flex-wrap m-2 p-2 pt-0 pb-0 mt-0 mb-0 me-0 pe-0">
                <i class="nav-link fa-solid fa-table-list fa-fw fa-fw align-self-center me-3"></i>
                <a class="nav-link flex-fill align-self-center me-auto" href="{reverse('aa_eveonline_sde_admin_page:index')}">
                    EVE SDE
                </a>
            </li>
        """

    def test_render_hook_success(self) -> None:
        """
        Test should show the link to the app in the navigation to user with access

        :return:
        :rtype:
        """

        self.client.force_login(user=self.user_with_access)

        response = self.client.get(path=reverse(viewname="authentication:dashboard"))

        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertContains(response=response, text=self.html_menu, html=True)

    def test_render_hook_fail(self) -> None:
        """
        Test should not show the link to the app in the
        navigation to user without access

        :return:
        :rtype:
        """

        self.client.force_login(user=self.user_without_access)

        response = self.client.get(path=reverse(viewname="authentication:dashboard"))

        self.assertEqual(first=response.status_code, second=HTTPStatus.OK)
        self.assertNotContains(response=response, text=self.html_menu, html=True)
