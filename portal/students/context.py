from django.conf import settings


def links(request):
    return {"SITE_URL": settings.SITE_URL, "LEARN_URL": settings.LEARN_URL, "IDP_URL": settings.IDP_URL}
