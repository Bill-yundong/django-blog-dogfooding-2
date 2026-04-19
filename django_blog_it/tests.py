from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django_blog_it.models import UserProfile

User = get_user_model()


class EditProfileValidationTestCase(TestCase):
    """测试编辑资料页面的后端校验逻辑"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        self.client = Client()
        self.client.login(username='testuser', password='testpassword123')
        self.edit_profile_url = reverse('django_blog_it:edit_profile')

    def test_bio_required_validation(self):
        """测试个人简介为空时的校验"""
        response = self.client.post(self.edit_profile_url, {
            'bio': '',
            'location': '北京',
            'website': 'https://example.com'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('errors', response.context)
        self.assertTrue(any('个人简介' in error for error in response.context['errors']))
        self.assertIn('bio', response.context['error_fields'])

    def test_location_required_validation(self):
        """测试所在地为空时的校验"""
        response = self.client.post(self.edit_profile_url, {
            'bio': '这是我的个人简介',
            'location': '',
            'website': 'https://example.com'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('errors', response.context)
        self.assertTrue(any('所在地' in error for error in response.context['errors']))
        self.assertIn('location', response.context['error_fields'])

    def test_both_bio_and_location_required_validation(self):
        """测试个人简介和所在地都为空时的校验"""
        response = self.client.post(self.edit_profile_url, {
            'bio': '',
            'location': '',
            'website': 'https://example.com'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('errors', response.context)
        self.assertEqual(len(response.context['errors']), 2)
        self.assertIn('bio', response.context['error_fields'])
        self.assertIn('location', response.context['error_fields'])

    def test_whitespace_only_bio_validation(self):
        """测试个人简介仅包含空白字符时的校验"""
        response = self.client.post(self.edit_profile_url, {
            'bio': '   ',
            'location': '上海',
            'website': ''
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('errors', response.context)
        self.assertTrue(any('个人简介' in error for error in response.context['errors']))

    def test_whitespace_only_location_validation(self):
        """测试所在地仅包含空白字符时的校验"""
        response = self.client.post(self.edit_profile_url, {
            'bio': '我是开发者',
            'location': '   ',
            'website': ''
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('errors', response.context)
        self.assertTrue(any('所在地' in error for error in response.context['errors']))

    def test_valid_profile_update(self):
        """测试有效的资料更新"""
        response = self.client.post(self.edit_profile_url, {
            'bio': '我是一名热爱编程的开发者',
            'location': '深圳',
            'website': 'https://mywebsite.com'
        })
        
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.endswith(f'/user/{self.user.username}/'))
        
        profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(profile.bio, '我是一名热爱编程的开发者')
        self.assertEqual(profile.location, '深圳')
        self.assertEqual(profile.website, 'https://mywebsite.com')

    def test_profile_update_with_stripped_content(self):
        """测试内容会被正确去除首尾空白"""
        response = self.client.post(self.edit_profile_url, {
            'bio': '  带有空格的简介  ',
            'location': '  广州  ',
            'website': ''
        })
        
        self.assertEqual(response.status_code, 302)
        
        profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(profile.bio, '带有空格的简介')
        self.assertEqual(profile.location, '广州')

    def test_unauthenticated_user_redirected(self):
        """测试未登录用户会被重定向"""
        self.client.logout()
        response = self.client.get(self.edit_profile_url)
        
        self.assertNotEqual(response.status_code, 200)
        self.assertIn(response.status_code, [302, 301])
