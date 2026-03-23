import requests
import sys
import json
import uuid
from datetime import datetime


class CodeFixAITester:
    def __init__(self, base_url="https://codefix-ai-6.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.conversation_id = None
        
    def log(self, message, level="INFO"):
        """Log test messages"""
        print(f"[{level}] {message}")
        
    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        self.log(f"Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                self.log(f"{name} - Status: {response.status_code}", "PASS")
                try:
                    return True, response.json() if response.content else {}
                except:
                    return True, {}
            else:
                self.log(f"{name} - Expected {expected_status}, got {response.status_code}", "FAIL")
                try:
                    error_detail = response.json()
                    self.log(f"Error response: {error_detail}", "ERROR")
                except:
                    self.log(f"Error response: {response.text[:200]}", "ERROR")
                return False, {}

        except Exception as e:
            self.log(f"{name} - Exception: {str(e)}", "ERROR")
            return False, {}

    def test_health_check(self):
        """Test health endpoint"""
        success, response = self.run_test("Health Check", "GET", "health", 200)
        return success
    
    def test_auth_login(self):
        """Test authentication login"""
        success, response = self.run_test(
            "Authentication Login",
            "POST",
            "auth/login",
            200,
            data={"email": "test@example.com", "password": "test1234"}
        )
        if success and 'token' in response:
            self.token = response['token']
            if 'user' in response:
                self.user_id = response['user'].get('id')
                self.log(f"Logged in as: {response['user'].get('email')}", "INFO")
            return True
        return False
    
    def test_auth_me(self):
        """Test getting current user info"""
        if not self.token:
            self.log("No token available for auth/me test", "SKIP")
            return False
        success, response = self.run_test("Get Current User", "GET", "auth/me", 200)
        return success
    
    def test_create_conversation_generate(self):
        """Test creating a code generation conversation"""
        if not self.token:
            self.log("No token available for conversation test", "SKIP")
            return False
            
        success, response = self.run_test(
            "Create Generation Conversation",
            "POST",
            "conversations",
            200,
            data={
                "type": "generate",
                "prompt": "Create a simple Python function that calculates factorial",
                "language": "python"
            }
        )
        if success and 'id' in response:
            self.conversation_id = response['id']
            self.log(f"Created conversation with ID: {self.conversation_id}", "INFO")
            # Validate response structure
            if 'messages' in response and len(response['messages']) >= 2:
                self.log("Conversation has both user and assistant messages", "INFO")
                return True
            else:
                self.log("Conversation missing expected messages structure", "WARN")
                return False
        return False
    
    def test_create_conversation_debug(self):
        """Test creating a debug conversation"""
        if not self.token:
            self.log("No token available for debug conversation test", "SKIP")
            return False
            
        success, response = self.run_test(
            "Create Debug Conversation",
            "POST",
            "conversations",
            200,
            data={
                "type": "debug",
                "prompt": "TypeError: Cannot read property 'map' of undefined",
                "code_context": "const items = data.items;\nconst mapped = items.map(item => item.name);"
            }
        )
        if success and 'id' in response:
            self.log(f"Created debug conversation with ID: {response['id']}", "INFO")
            return True
        return False
    
    def test_send_follow_up_message(self):
        """Test sending follow-up message to conversation"""
        if not self.token or not self.conversation_id:
            self.log("No token or conversation ID available for follow-up test", "SKIP")
            return False
            
        success, response = self.run_test(
            "Send Follow-up Message",
            "POST",
            f"conversations/{self.conversation_id}/messages",
            200,
            data={"content": "Add error handling to the factorial function"}
        )
        if success:
            if 'user_message' in response and 'assistant_message' in response:
                self.log("Follow-up message processed successfully", "INFO")
                return True
            else:
                self.log("Follow-up response missing expected structure", "WARN")
        return success
    
    def test_list_conversations(self):
        """Test listing conversations"""
        if not self.token:
            self.log("No token available for list conversations test", "SKIP")
            return False
            
        success, response = self.run_test("List Conversations", "GET", "conversations", 200)
        if success:
            if 'conversations' in response and 'total' in response:
                self.log(f"Found {response['total']} conversations", "INFO")
                return True
            else:
                self.log("List conversations response missing expected structure", "WARN")
        return success
    
    def test_get_single_conversation(self):
        """Test getting a single conversation"""
        if not self.token or not self.conversation_id:
            self.log("No token or conversation ID available for get conversation test", "SKIP")
            return False
            
        success, response = self.run_test(
            "Get Single Conversation",
            "GET",
            f"conversations/{self.conversation_id}",
            200
        )
        if success:
            if 'messages' in response and 'type' in response:
                self.log(f"Retrieved conversation with {len(response['messages'])} messages", "INFO")
                return True
            else:
                self.log("Get conversation response missing expected structure", "WARN")
        return success
    
    def test_get_settings(self):
        """Test getting user settings"""
        if not self.token:
            self.log("No token available for settings test", "SKIP")
            return False
            
        success, response = self.run_test("Get Settings", "GET", "settings", 200)
        if success:
            expected_keys = ['default_language', 'editor_font_size', 'name']
            if all(key in response for key in expected_keys):
                self.log("Settings response has all expected fields", "INFO")
                return True
            else:
                self.log("Settings response missing expected fields", "WARN")
        return success
    
    def test_update_settings(self):
        """Test updating user settings"""
        if not self.token:
            self.log("No token available for update settings test", "SKIP")
            return False
            
        success, response = self.run_test(
            "Update Settings",
            "PUT",
            "settings",
            200,
            data={
                "name": "Test User Updated",
                "default_language": "javascript",
                "editor_font_size": 16
            }
        )
        if success:
            if 'message' in response and response.get('default_language') == 'javascript':
                self.log("Settings updated successfully", "INFO")
                return True
            else:
                self.log("Settings update response missing expected confirmation", "WARN")
        return success
    
    def test_delete_conversation(self):
        """Test deleting a conversation"""
        if not self.token or not self.conversation_id:
            self.log("No token or conversation ID available for delete test", "SKIP")
            return False
            
        success, response = self.run_test(
            "Delete Conversation",
            "DELETE",
            f"conversations/{self.conversation_id}",
            200
        )
        if success and response.get('message') == 'Deleted successfully':
            self.log("Conversation deleted successfully", "INFO")
            return True
        return success
    
    def test_legacy_endpoints(self):
        """Test legacy generate-code and debug-error endpoints"""
        if not self.token:
            self.log("No token available for legacy endpoints test", "SKIP")
            return False
        
        # Test legacy code generation
        success1, _ = self.run_test(
            "Legacy Generate Code",
            "POST",
            "generate-code",
            200,
            data={"prompt": "Create a simple hello world function", "language": "python"}
        )
        
        # Test legacy debug
        success2, _ = self.run_test(
            "Legacy Debug Error",
            "POST",
            "debug-error",
            200,
            data={
                "error_message": "SyntaxError: invalid syntax",
                "code_context": "print('hello world'"
            }
        )
        
        return success1 and success2
    
    def test_history_endpoints(self):
        """Test history-related endpoints"""
        if not self.token:
            self.log("No token available for history test", "SKIP")
            return False
            
        success, response = self.run_test("Get History", "GET", "history", 200)
        if success and 'items' in response:
            self.log(f"History contains {len(response['items'])} items", "INFO")
            return True
        return success

    def run_all_tests(self):
        """Run comprehensive test suite"""
        self.log("=" * 60, "INFO")
        self.log("Starting CodeFixAI Backend Test Suite", "INFO")
        self.log("=" * 60, "INFO")
        
        test_results = {}
        
        # Health check
        test_results['health'] = self.test_health_check()
        
        # Authentication
        test_results['login'] = self.test_auth_login()
        test_results['auth_me'] = self.test_auth_me()
        
        # Conversation APIs (core new feature)
        test_results['create_conversation_generate'] = self.test_create_conversation_generate()
        test_results['create_conversation_debug'] = self.test_create_conversation_debug()
        test_results['send_follow_up'] = self.test_send_follow_up_message()
        test_results['list_conversations'] = self.test_list_conversations()
        test_results['get_conversation'] = self.test_get_single_conversation()
        test_results['delete_conversation'] = self.test_delete_conversation()
        
        # Settings APIs (core new feature)
        test_results['get_settings'] = self.test_get_settings()
        test_results['update_settings'] = self.test_update_settings()
        
        # Legacy endpoints
        test_results['legacy_endpoints'] = self.test_legacy_endpoints()
        
        # History
        test_results['history'] = self.test_history_endpoints()
        
        # Summary
        self.log("=" * 60, "INFO")
        self.log("Test Summary", "INFO")
        self.log("=" * 60, "INFO")
        
        passed_tests = []
        failed_tests = []
        
        for test_name, result in test_results.items():
            if result:
                passed_tests.append(test_name)
            else:
                failed_tests.append(test_name)
                
        self.log(f"Total Tests Run: {self.tests_run}", "INFO")
        self.log(f"Tests Passed: {self.tests_passed}", "INFO")
        self.log(f"Tests Failed: {self.tests_run - self.tests_passed}", "INFO")
        self.log(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%", "INFO")
        
        if failed_tests:
            self.log(f"Failed Tests: {', '.join(failed_tests)}", "ERROR")
            
        # Return success if most critical tests pass
        critical_tests = ['health', 'login', 'create_conversation_generate', 'get_settings']
        critical_passed = sum(1 for test in critical_tests if test_results.get(test, False))
        
        return critical_passed >= 3  # At least 3 of 4 critical tests must pass


def main():
    tester = CodeFixAITester()
    success = tester.run_all_tests()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())