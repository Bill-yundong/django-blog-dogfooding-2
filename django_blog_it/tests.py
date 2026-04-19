from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import UserProfile

User = get_user_model()


class EditProfileViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )
        self.edit_profile_url = reverse('django_blog_it:edit_profile')

    def test_edit_profile_requires_login(self):
        """测试编辑资料页面需要登录"""
        response = self.client.get(self.edit_profile_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_edit_profile_get_authenticated(self):
        """测试已登录用户可以访问编辑资料页面"""
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(self.edit_profile_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'django_blog_it/user/edit_profile.html')

    def test_edit_profile_empty_bio_rejected(self):
        """测试空的个人简介会被拒绝 - Bug修复验证"""
        self.client.login(username='testuser', password='testpassword')

        # 提交空的 bio 和有效的 location
        response = self.client.post(self.edit_profile_url, {
            'bio': '',
            'location': '北京',
            'website': ''
        })

        # 应该返回 200 并显示错误，而不是重定向
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '个人简介不能为空')
        self.assertIn('bio', response.context['error_fields'])

    def test_edit_profile_empty_location_rejected(self):
        """测试空的所在地会被拒绝 - Bug修复验证"""
        self.client.login(username='testuser', password='testpassword')

        # 提交有效的 bio 和空的 location
        response = self.client.post(self.edit_profile_url, {
            'bio': '这是一个测试简介',
            'location': '',
            'website': ''
        })

        # 应该返回 200 并显示错误，而不是重定向
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '所在地不能为空')
        self.assertIn('location', response.context['error_fields'])

    def test_edit_profile_both_fields_empty_rejected(self):
        """测试两个必填字段都为空时被拒绝 - Bug修复验证"""
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(self.edit_profile_url, {
            'bio': '',
            'location': '',
            'website': ''
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '个人简介不能为空')
        self.assertContains(response, '所在地不能为空')
        self.assertIn('bio', response.context['error_fields'])
        self.assertIn('location', response.context['error_fields'])

    def test_edit_profile_whitespace_only_rejected(self):
        """测试仅包含空白字符的字段被拒绝 - Bug修复验证"""
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(self.edit_profile_url, {
            'bio': '   ',
            'location': '   ',
            'website': ''
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '个人简介不能为空')
        self.assertContains(response, '所在地不能为空')

    def test_edit_profile_valid_data_accepted(self):
        """测试有效的数据可以正常保存"""
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(self.edit_profile_url, {
            'bio': '这是我的个人简介',
            'location': '上海',
            'website': 'https://example.com'
        })

        # 应该重定向到用户资料页
        self.assertEqual(response.status_code, 302)
        self.assertIn('/user/testuser/', response.url)

        # 验证数据已保存
        profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(profile.bio, '这是我的个人简介')
        self.assertEqual(profile.location, '上海')
        self.assertEqual(profile.website, 'https://example.com')

    def test_edit_profile_preserves_data_on_error(self):
        """测试校验失败时保留用户已输入的数据 - Bug修复验证"""
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(self.edit_profile_url, {
            'bio': '',  # 空值触发错误
            'location': '广州',  # 有效值应被保留
            'website': 'https://mysite.com'
        })

        self.assertEqual(response.status_code, 200)
        # 验证表单中保留了已输入的数据
        self.assertContains(response, '广州')
        self.assertContains(response, 'https://mysite.com')


class UserProfileModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )

    def test_profile_created_on_access(self):
        """测试访问 profile 时自动创建 UserProfile"""
        profile, created = UserProfile.objects.get_or_create(user=self.user)
        self.assertTrue(created)
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.bio, '')
        self.assertEqual(profile.location, '')

    def test_profile_str_representation(self):
        """测试 UserProfile 的字符串表示"""
        profile = UserProfile.objects.create(user=self.user)
        self.assertEqual(str(profile), "testuser's profile")
