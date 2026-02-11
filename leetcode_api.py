import requests
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class LeetCodeAPI:
    """Handle LeetCode API interactions via GraphQL and REST."""

    def __init__(self, session_cookie: str, csrf_token: str, username: str):
        self.session_cookie = session_cookie
        self.csrf_token = csrf_token
        self.username = username
        self.graphql_url = "https://leetcode.com/graphql"
        self.headers = {
            "Content-Type": "application/json",
            "Cookie": f"LEETCODE_SESSION={session_cookie}",
            "X-CSRFToken": csrf_token,
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://leetcode.com/",
        }

    def fetch_recent_submissions(self, limit: int = 20) -> List[Dict]:
        """
        Fetch recent submissions using GraphQL.

        Returns list of submissions with:
        - id (submission_id)
        - status
        - statusDisplay
        - lang
        - timestamp
        - question (title, titleSlug)
        """
        query = """
        query recentSubmissionList($username: String!, $limit: Int!) {
            recentSubmissionList(username: $username, limit: $limit) {
                id
                title
                titleSlug
                timestamp
                statusDisplay
                lang
                langName
            }
        }
        """

        variables = {"username": self.username, "limit": limit}
        payload = {
            "operationName": "recentSubmissionList",
            "query": query,
            "variables": variables
        }

        try:
            response = requests.post(
                self.graphql_url,
                json=payload,
                headers=self.headers,
                timeout=10,
            )
            response.raise_for_status()

            data = response.json()

            if "errors" in data:
                logger.error(f"GraphQL error: {data['errors']}")
                return []

            submissions = data.get("data", {}).get("recentSubmissionList", [])
            logger.info(f"Fetched {len(submissions)} recent submissions")
            return submissions

        except requests.RequestException as e:
            logger.error(f"Error fetching submissions: {e}")
            return []

    def fetch_submission_detail(self, submission_id: str) -> Optional[Dict]:
        """
        Fetch detailed submission code using GraphQL.

        Returns:
        - code (source code)
        - runtime
        - memory
        - lang
        """
        query = """
        query submissionDetails($id: Int!) {
            submissionDetails(submissionId: $id) {
                code
                runtime
                memory
                statusCode
                runtimeDisplay
                memoryDisplay
                lang {
                    name
                    verboseName
                }
            }
        }
        """

        variables = {"id": int(submission_id)}
        payload = {
            "operationName": "submissionDetails",
            "query": query,
            "variables": variables
        }

        try:
            response = requests.post(
                self.graphql_url,
                json=payload,
                headers=self.headers,
                timeout=10,
            )
            response.raise_for_status()

            data = response.json()

            if "errors" in data:
                logger.debug(f"GraphQL error for submission {submission_id}: {data['errors']}")
                return None

            submission = data.get("data", {}).get("submissionDetails", {})
            if submission and submission.get("code"):
                logger.info(f"Fetched details for submission {submission_id}")
                lang_name = submission.get("lang", {}).get("name", "")
                return {
                    "code": submission.get("code"),
                    "runtime": submission.get("runtimeDisplay"),
                    "memory": submission.get("memoryDisplay"),
                    "lang": lang_name,
                }
            else:
                logger.warning(f"No code found for submission {submission_id}")
                return None

        except requests.exceptions.HTTPError as e:
            logger.debug(f"HTTP error {e.response.status_code} for submission {submission_id}")
            return None
        except requests.RequestException as e:
            logger.error(f"Error fetching submission detail {submission_id}: {e}")
            return None

    def filter_accepted(self, submissions: List[Dict]) -> List[Dict]:
        """Filter only accepted submissions."""
        accepted = [s for s in submissions if s.get("statusDisplay") == "Accepted"]
        logger.info(f"Found {len(accepted)} accepted submissions")
        return accepted

    def test_connection(self) -> bool:
        """Test if LeetCode connection is valid."""
        try:
            submissions = self.fetch_recent_submissions(limit=1)
            return len(submissions) > 0
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
