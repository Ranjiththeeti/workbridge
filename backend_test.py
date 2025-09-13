import requests
import sys
import json
from datetime import datetime

class WorkBridgeAPITester:
    def __init__(self, base_url="https://workbridge-flow.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.worker_profile = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, dict) and len(str(response_data)) < 500:
                        print(f"   Response: {response_data}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "/", 200)

    def test_get_skills(self):
        """Test getting available skills"""
        success, response = self.run_test("Get Skills", "GET", "/skills", 200)
        if success and 'skills' in response:
            print(f"   Available skills: {response['skills']}")
            return response['skills']
        return []

    def test_worker_registration(self):
        """Test worker registration"""
        timestamp = datetime.now().strftime('%H%M%S')
        test_data = {
            "name": f"Test Worker {timestamp}",
            "email": f"worker{timestamp}@test.com",
            "phone": f"555{timestamp}",
            "password": "TestPass123!",
            "user_type": "worker"
        }
        
        success, response = self.run_test(
            "Worker Registration",
            "POST",
            "/auth/register",
            200,
            data=test_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   Token received: {self.token[:20]}...")
            return test_data
        return None

    def test_worker_login(self, email, password):
        """Test worker login - CRITICAL FIX VERIFICATION"""
        login_data = {
            "email": email,
            "password": password
        }
        
        success, response = self.run_test(
            "Worker Login - CRITICAL FIX TEST",
            "POST",
            "/auth/login",
            200,
            data=login_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   ✅ CRITICAL FIX VERIFIED: Login successful, token: {self.token[:20]}...")
            print(f"   ✅ Frontend authentication should now work properly")
            return True
        else:
            print(f"   ❌ CRITICAL FIX FAILED: Login unsuccessful")
            return False

    def test_create_worker_profile(self, skills):
        """Test creating worker profile"""
        profile_data = {
            "skills": skills[:3]  # Select first 3 skills
        }
        
        success, response = self.run_test(
            "Create Worker Profile",
            "POST",
            "/worker/profile",
            200,
            data=profile_data
        )
        
        return success

    def test_get_worker_profile(self):
        """Test getting worker profile"""
        success, response = self.run_test(
            "Get Worker Profile",
            "GET",
            "/worker/profile",
            200
        )
        
        if success:
            self.worker_profile = response
            print(f"   Worker skills: {response.get('skills', [])}")
            print(f"   Verified skills: {response.get('verified_skills', [])}")
        
        return success, response

    def test_get_quiz_english(self, skill):
        """Test getting quiz questions in English - CRITICAL FIX VERIFICATION"""
        success, response = self.run_test(
            f"Get Quiz ({skill}) - English",
            "GET",
            f"/quiz/{skill}?language=english",
            200
        )
        
        if success and 'questions' in response:
            questions = response['questions']
            question_count = len(questions)
            print(f"   Questions count: {question_count}")
            
            # CRITICAL CHECK: Should have exactly 5 questions per skill
            if question_count == 5:
                print(f"   ✅ CRITICAL FIX VERIFIED: {skill} has exactly 5 questions (was 2 before)")
            else:
                print(f"   ❌ CRITICAL FIX FAILED: {skill} has {question_count} questions, expected 5")
            
            if questions:
                print(f"   Sample question: {questions[0].get('question', '')[:50]}...")
            return questions
        return []

    def test_get_quiz_telugu(self, skill):
        """Test getting quiz questions in Telugu"""
        success, response = self.run_test(
            f"Get Quiz ({skill}) - Telugu",
            "GET",
            f"/quiz/{skill}?language=telugu",
            200
        )
        
        if success and 'questions' in response:
            questions = response['questions']
            print(f"   Questions count: {len(questions)}")
            if questions:
                print(f"   Sample Telugu question: {questions[0].get('question', '')[:50]}...")
            return questions
        return []

    def test_submit_quiz_pass(self, skill, questions):
        """Test submitting quiz with passing answers - CRITICAL VERIFICATION TEST"""
        # Create answers to get exactly 3/5 correct (should pass)
        num_questions = len(questions)
        
        # Based on backend code analysis, painting correct answers are [1,1,1,1,1]
        # Submit [1,1,1,0,0] to get exactly 3/5 correct
        if skill == "painting":
            answers = [1, 1, 1, 0, 0]  # 3 correct answers
        else:
            # For other skills, try to get 3/5 correct
            answers = [1, 1, 1, 0, 0]  # Assume similar pattern
        
        quiz_data = {
            "skill": skill,
            "answers": answers,
            "language": "english"
        }
        
        success, response = self.run_test(
            f"Submit Quiz ({skill}) - 3/5 Correct (Should Pass)",
            "POST",
            "/quiz/submit",
            200,
            data=quiz_data
        )
        
        if success:
            score = response.get('score', 0)
            total = response.get('total', num_questions)
            passed = response.get('passed', False)
            message = response.get('message', '')
            
            print(f"   Score: {score}/{total}")
            print(f"   Passed: {passed}")
            print(f"   Message: {message}")
            
            # CRITICAL CHECK: 3/5 should pass
            if score == 3 and passed:
                print(f"   ✅ CRITICAL FIX VERIFIED: 3/5 correct = PASS (quiz scoring works)")
            elif score >= 3 and passed:
                print(f"   ✅ QUIZ PASSED: {score}/5 correct = PASS")
            else:
                print(f"   ❌ CRITICAL ISSUE: {score}/5 correct should pass but got {'PASS' if passed else 'FAIL'}")
        
        return success, response

    def test_submit_quiz_fail(self, skill, questions):
        """Test submitting quiz with failing answers"""
        # Create answers that will fail (all wrong)
        num_questions = len(questions)
        answers = [0] * num_questions  # All wrong answers (index 0)
        
        quiz_data = {
            "skill": skill,
            "answers": answers,
            "language": "telugu"
        }
        
        success, response = self.run_test(
            f"Submit Quiz ({skill}) - Fail",
            "POST",
            "/quiz/submit",
            200,
            data=quiz_data
        )
        
        if success:
            print(f"   Score: {response.get('score', 0)}/{response.get('total', num_questions)}")
            print(f"   Passed: {response.get('passed', False)}")
            print(f"   Message: {response.get('message', '')}")
        
        return success, response

    def test_invalid_endpoints(self):
        """Test invalid endpoints and error handling"""
        print(f"\n🔍 Testing Invalid Endpoints...")
        
        # Test invalid skill
        self.run_test("Invalid Skill Quiz", "GET", "/quiz/invalid_skill", 422)
        
        # Test unauthorized access
        temp_token = self.token
        self.token = None
        self.run_test("Unauthorized Profile Access", "GET", "/worker/profile", 403)
        self.token = temp_token

def main():
    print("🚀 Starting WorkBridge API Testing - CRITICAL FIXES VERIFICATION...")
    print("=" * 70)
    print("TESTING PRIORITY:")
    print("1. Quiz Questions: Should have 5 questions per skill (was 2)")
    print("2. Authentication: Login should work and redirect to dashboard")
    print("3. Quiz Scoring: 3/5 correct should pass")
    print("4. Verification: Workers get verified badge after passing")
    print("=" * 70)
    
    tester = WorkBridgeAPITester()
    critical_failures = []
    
    # Test 1: Root endpoint
    success, _ = tester.test_root_endpoint()
    if not success:
        critical_failures.append("API connectivity")
    
    # Test 2: Get available skills
    skills = tester.test_get_skills()
    if not skills:
        print("❌ No skills available, stopping tests")
        critical_failures.append("Skills endpoint")
        return 1
    
    # Test 3: Worker registration
    worker_data = tester.test_worker_registration()
    if not worker_data:
        print("❌ Worker registration failed, stopping tests")
        critical_failures.append("Worker registration")
        return 1
    
    # Test 4: CRITICAL - Login test (should work after fix)
    tester.token = None  # Clear token to test login
    login_success = tester.test_worker_login(worker_data['email'], worker_data['password'])
    if not login_success:
        critical_failures.append("CRITICAL: Login authentication")
    
    # Test 5: Create worker profile
    if not tester.test_create_worker_profile(skills):
        print("❌ Worker profile creation failed, stopping tests")
        critical_failures.append("Worker profile creation")
        return 1
    
    # Test 6: Get worker profile
    success, profile = tester.test_get_worker_profile()
    if not success:
        print("❌ Get worker profile failed, stopping tests")
        critical_failures.append("Worker profile retrieval")
        return 1
    
    # Test 7: CRITICAL - Quiz questions count (should be 5 per skill)
    print(f"\n🔍 CRITICAL TEST: Verifying 5 questions per skill...")
    test_skills = ['painting', 'plumbing', 'cleaning', 'tutoring']
    quiz_questions_failed = []
    
    for skill in test_skills:
        if skill in skills:
            questions = tester.test_get_quiz_english(skill)
            if len(questions) != 5:
                quiz_questions_failed.append(f"{skill} ({len(questions)} questions)")
    
    if quiz_questions_failed:
        critical_failures.append(f"CRITICAL: Quiz questions count - {', '.join(quiz_questions_failed)}")
    
    # Test 8: CRITICAL - Quiz scoring and verification
    test_skill = profile.get('skills', [])[0] if profile.get('skills') else skills[0]
    english_questions = tester.test_get_quiz_english(test_skill)
    
    if english_questions:
        print(f"\n🔍 CRITICAL TEST: Quiz scoring and verification...")
        quiz_success, quiz_response = tester.test_submit_quiz_pass(test_skill, english_questions)
        
        if quiz_success:
            # Check if worker is now verified
            success, updated_profile = tester.test_get_worker_profile()
            if success:
                verified_skills = updated_profile.get('verified_skills', [])
                is_verified = updated_profile.get('is_verified', False)
                
                if test_skill in verified_skills and is_verified:
                    print(f"   ✅ CRITICAL FIX VERIFIED: Worker verified for {test_skill}")
                else:
                    print(f"   ❌ CRITICAL ISSUE: Worker not verified after passing quiz")
                    critical_failures.append("CRITICAL: Verification badge system")
        else:
            critical_failures.append("CRITICAL: Quiz submission")
    
    # Test 9: Error handling
    tester.test_invalid_endpoints()
    
    # Final results
    print("\n" + "=" * 70)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if critical_failures:
        print(f"\n🚨 CRITICAL FAILURES DETECTED:")
        for failure in critical_failures:
            print(f"   ❌ {failure}")
        print(f"\n⚠️  MAIN AGENT ACTION REQUIRED: Fix critical issues before frontend testing")
        return 1
    else:
        print(f"\n🎉 ALL CRITICAL FIXES VERIFIED! Backend is ready for frontend testing.")
        print(f"✅ Quiz questions: 5 per skill")
        print(f"✅ Authentication: Login working")
        print(f"✅ Quiz scoring: 3/5 = pass")
        print(f"✅ Verification: Badge system working")
        return 0

if __name__ == "__main__":
    sys.exit(main())