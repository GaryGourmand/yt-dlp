
from .common import InfoExtractor
from ..utils import int_or_none


class PMVHavenIE(InfoExtractor):
    _VALID_URL = r'https?://(?:\w+\.)?pmvhaven\.com/video/[a-zA-Z0-9-]+_(?P<id>[a-z0-9]+)'
    _TEST = {
        'url': 'https://pmvhaven.com/video/tiktok-booty-pmv-2_6441b7a7c0ec5432b3eaff75?from=home',
        'info_dict': {
            'id': '6441b7a7c0ec5432b3eaff75',
            'ext': 'm3u8',
            'title': 'Tiktok booty pmv 2',
            'description': '',
            'duration': 241,
            'uploader': 'Goontard',
            'thumbnail': 'https://storage.pmvhaven.com/6441b7a0c0ec5432b3eaff73/thumbnail/6441b7a0c0ec5432b3eaff73.webp',
            'categories': 'count:5',
            'age_limit': 18,
        },
    }

    def _real_extract(self, url):
        video_id = self._match_id(url)

        info = self._download_json(
            f'https://pmvhaven.com/api/videos/{video_id}/watch-page', video_id,
            note='Downloading metadata').get('data', {}).get('video', {})

        if isinstance(info, list):
            info = info[0]

        title = info.get('title')
        description = info.get('description')
        upload_date = info.get('publishDate')
        uploader = info.get('uploader')
        thumbnail = info.get('thumbnailUrl')
        duration = info.get('durationSeconds')
        categories = list(info.get('tags', []))

        result = {
            'id': video_id,
            'title': title,
            'description': description,
            'duration': duration,
            'upload_date': upload_date,
            'uploader': uploader,
            'thumbnail': thumbnail,
            'categories': categories,
            'age_limit': 18,
        }

        hls_variants = info.get('hlsVariants', [])
        transcoded_versions = info.get('transcodedVersions', [])

        if len(hls_variants) > 0:
            formats = []
            for variant in hls_variants:
                variant_url = variant.get('playlistUrl')
                if variant_url:
                    formats.append({
                        'url': variant_url,
                        'height': int_or_none(variant.get('height')),
                        'width': int_or_none(variant.get('width')),
                        'resolution': variant.get('resolution'),
                    })
            formats = sorted(formats, key=lambda d: d['width'])

            result['formats'] = formats
        elif len(transcoded_versions) > 0:
            formats = []
            for version in transcoded_versions:
                version_url = version.get('url')
                if version_url:
                    formats.append({
                        'url': version_url,
                        'height': int_or_none(version.get('height')),
                        'width': int_or_none(version.get('width')),
                        'resolution': version.get('resolution'),
                    })
            formats = sorted(formats, key=lambda d: d['width'])

            result['formats'] = formats
        else:
            result['url'] = info.get('videoUrl')

        return result
