from core.models import Post
from core.services.instagram_client import InstagramClient, InstagramAPIError


class SyncService:
    def __init__(self, client=None):
        self.client = client or InstagramClient()
    
    def _upsert_post(self, media_data):
        defaults = {
            'caption': media_data.get('caption', ''),
            'media_type': media_data['media_type'],
            'media_url': media_data.get('media_url'),
            'permalink': media_data['permalink'],
            'username': media_data['username'],
            'timestamp': media_data['timestamp'],
        }
        
        return Post.objects.update_or_create(
            instagram_post_id=media_data['id'],
            defaults=defaults
        )
    
    def sync_all(self):
        stats = {
            'total_fetched': 0, 'created': 0, 'updated': 0,
            'failed': 0, 'errors': []
        }
        
        try:
            media_list = self.client.get_all_user_media()
            stats['total_fetched'] = len(media_list)
            
            for media in media_list:
                try:
                    _, created = self._upsert_post(media)
                    if created:
                        stats['created'] += 1
                    else:
                        stats['updated'] += 1
                except Exception as e:
                    stats['failed'] += 1
                    stats['errors'].append({
                        'media_id': media.get('id'),
                        'error': str(e)
                    })
        except InstagramAPIError as e:
            stats['errors'].append({'error': e.message})
        except Exception as e:
            stats['errors'].append({'error': str(e)})
        
        return stats
    
    def sync_recent(self, limit=25):
        stats = {
            'total_fetched': 0, 'created': 0, 'updated': 0,
            'failed': 0, 'errors': []
        }
        
        try:
            response = self.client.get_user_media(limit=limit)
            media_list = response.get('data', [])
            stats['total_fetched'] = len(media_list)
            
            for media in media_list:
                try:
                    _, created = self._upsert_post(media)
                    if created:
                        stats['created'] += 1
                    else:
                        stats['updated'] += 1
                except Exception as e:
                    stats['failed'] += 1
                    stats['errors'].append({
                        'media_id': media.get('id'),
                        'error': str(e)
                    })
        except InstagramAPIError as e:
            stats['errors'].append({'error': e.message})
        except Exception as e:
            stats['errors'].append({'error': str(e)})
        
        return stats