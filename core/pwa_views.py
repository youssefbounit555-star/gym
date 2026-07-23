from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.views.decorators.cache import never_cache


def manifest(request):
    return JsonResponse(
        {
            "name": "FitForge Daily Coach",
            "short_name": "FitForge",
            "description": "مدربك اليومي للتمرين والتغذية والاستشفاء",
            "start_url": reverse("dashboard"),
            "scope": "/",
            "display": "standalone",
            "background_color": "#eef1f5",
            "theme_color": "#111114",
            "lang": "ar",
            "dir": "rtl",
            "icons": [],
        },
        content_type="application/manifest+json",
    )


@never_cache
def service_worker(request):
    script = r'''
const CACHE_NAME = "fitforge-shell-v3";
const SHELL = ["/dashboard/", "/programs/", "/workout-log/", "/static/core/styles.css", "/static/core/app.js"];
self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL)).catch(() => null));
  self.skipWaiting();
});
self.addEventListener("activate", (event) => {
  event.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key)))));
  self.clients.claim();
});
self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith(fetch(event.request).then((response) => {
    const copy = response.clone();
    caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
    return response;
  }).catch(() => caches.match(event.request).then((cached) => cached || caches.match("/dashboard/"))));
});
'''
    return HttpResponse(script, content_type="application/javascript")
