import re

from requests.exceptions import RequestException

RETRY_ON = (RequestException, TimeoutError, ConnectionError)

TITLE_CLEANUP_PATTERN = re.compile(
    r"""
    (?:
        \s*-\s*(?:Remastered|Live|Mono|Stereo|Radio\sEdit|Single\sVersion).*
        | \s*\((?:[^)]*(?:Remastered|Live|Mono|Stereo|Radio\sEdit|Single\sVersion)[^)]*)\)
        | \s*\[(?:[^\]]*(?:Remastered|Live|Mono|Stereo|Radio\sEdit|Single\sVersion)[^\]]*)\]
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)
