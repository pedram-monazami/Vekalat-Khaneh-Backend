from core.models import ContactMessage

def unread_messages_count(request):
    if request.user.is_authenticated and request.user.role in ['admin', 'assistant']:
        count = ContactMessage.objects.filter(status='not_answered').count()
        return {'unread_messages_count': count}
    return {}