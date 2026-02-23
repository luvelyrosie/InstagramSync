import requests
from django.conf import settings
from typing import Optional
from urllib.parse import urljoin


class InstagramAPIError(Exception):
    def __init__(self, message, status_code=None, response_data=None):
        self.message = message
        self.status_code = status_code
        self.response_data = response_data
        super().__init__(self.message)


class InstagramClient:
    def __init__(self, access_token: Optional[str] = None, api_version: str = 'v25.0'):
        self.access_token = access_token or settings.INSTAGRAM_ACCESS_TOKEN
        if not self.access_token:
            raise ValueError("Instagram access token is required")
            
        self.base_url = f"https://graph.instagram.com/{api_version}"
        self.session = requests.Session()
        self.session.params = {'access_token': self.access_token}
        self._user_id = None

    def _request(self, method, endpoint, **kwargs):
        url = urljoin(self.base_url, endpoint.lstrip('/'))
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            error_data = {}
            try:
                error_data = response.json()
            except:
                pass
                
            status_code = response.status_code
            error_msg = error_data.get('error', {}).get('message', str(e))
            
            if status_code == 404:
                raise InstagramAPIError("Resource not found", status_code, error_data)
            elif status_code == 429:
                raise InstagramAPIError("Rate limit exceeded", status_code, error_data)
            elif status_code in (401, 403):
                raise InstagramAPIError("Authentication failed", status_code, error_data)
            else:
                raise InstagramAPIError(error_msg, status_code, error_data)
            
        except requests.exceptions.ConnectionError:
            raise InstagramAPIError("Network connection error", 503)
        except requests.exceptions.Timeout:
            raise InstagramAPIError("Request timeout", 504)
        except Exception as e:
            raise InstagramAPIError(str(e), 500)

    def get_user_id(self):
        if self._user_id:
            return self._user_id
            
        params = {'fields': 'user_id,username'}
        response = self._request('GET', '/me', params=params)
        self._user_id = response.get('user_id')
        
        if not self._user_id:
            raise InstagramAPIError("Could not retrieve user ID", 500)
        return self._user_id

    def get_username(self):
        params = {'fields': 'username'}
        response = self._request('GET', '/me', params=params)
        return response.get('username')

    def get_user_media(self, limit=25, after=None):
        user_id = self.get_user_id()
        
        params = {
            'fields': 'id,caption,media_type,media_url,permalink,timestamp,username',
            'limit': min(limit, 50)
        }
        if after:
            params['after'] = after
            
        return self._request('GET', f'/{user_id}/media', params=params)

    def get_all_user_media(self):
        all_media = []
        after = None
        
        while True:
            response = self.get_user_media(limit=50, after=after)
            data = response.get('data', [])
            all_media.extend(data)
            
            pagination = response.get('paging', {})
            after = pagination.get('cursors', {}).get('after')
            if not after:
                break
                
        return all_media

    def get_media(self, media_id):
        params = {
            'fields': 'id,caption,media_type,media_url,permalink,timestamp,username'
        }
        return self._request('GET', f'/{media_id}', params=params)

    def post_comment(self, media_id, message):
        if not message or not message.strip():
            raise ValueError("Comment cannot be empty")
        data = {'message': message.strip()}
        return self._request('POST', f'/{media_id}/comments', data=data)