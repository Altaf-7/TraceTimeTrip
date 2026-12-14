import hashlib
import json
from  django.core.cache import cache
from django.http import HttpResponse

class PostResponseCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.cached_paths = ["api/v1/trace/"]

    def __call__(self, request):
        # Only intercept POST requests to your specific endpoint
        if request.method == 'POST' and request.path in self.cached_paths:
            try:
                # Sort keys so {"a":1, "b":2} and {"b":2, "a":1} produce the same hash
                body_data = json.loads(request.body.decode("utf-8"))
                normalized = json.dumps(body_data, sort_keys=True)
                body_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
                cache_key = f"endpoint:{request.path}:{body_hash}"
            except (json.JSONDecodeError, UnicodeDecodeError):
                return self.get_response(request)

            # 1. Return cached response if it exists
            cached_response = cache.get(cache_key)
            if cached_response is not None:
                return HttpResponse(
                    cached_response,
                    content_type="application/json",
                    status=200,
                )

            # 2. Otherwise, run the view and cache the result for 1 hour (3600s)
            response = self.get_response(request)
            if response.status_code==200:
                cache.set(cache_key,response,timeout=3600)
            return response

        return self.get_response(request)