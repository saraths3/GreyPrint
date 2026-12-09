# core/templatetags/profile_tags.py
from django import template
from allauth.socialaccount.models import SocialAccount

register = template.Library()

@register.simple_tag
def get_avatar_url(user):
    if not user.is_authenticated:
        return ""
    
    social_account = SocialAccount.objects.filter(user=user).first()
    
    if social_account:
        provider = social_account.provider
        data = social_account.extra_data
        if provider == 'google' and 'picture' in data:
            return data['picture']
        elif provider == 'github' and 'avatar_url' in data:
            return data['avatar_url']
    
    # Fallback for email users
    name = user.get_full_name() or user.email
    return f"https://ui-avatars.com/api/?name={name}&background=b8bb26&color=282828&bold=true"