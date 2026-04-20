from .models import Tenant


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tenant = None
        slug = request.GET.get('org') or self._slug_from_session(request)
        if slug:
            try:
                tenant = Tenant.objects.get(slug=slug, is_active=True)
                request.session['tenant_slug'] = slug
            except Tenant.DoesNotExist:
                pass
        elif request.user.is_authenticated and hasattr(request.user, 'tenant') and request.user.tenant:
            tenant = request.user.tenant
        request.tenant = tenant
        return self.get_response(request)

    def _slug_from_session(self, request):
        return request.session.get('tenant_slug')
