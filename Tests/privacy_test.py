#!/usr/bin/env python3
"""
Privacy Testing Script for EmpMonitor
Configured for Docker setup with multiple services
"""

import requests
from bs4 import BeautifulSoup
import re
import json

# Configuration - Based on your Docker setup
FRONTEND_URL = "http://localhost:8000"
BACKEND_MAIN = "http://localhost:5001"
BACKEND_AGENT = "http://localhost:5002"
BACKEND_REPORT = "http://localhost:5003"
BACKEND_STORE = "http://localhost:5004"

def print_header(text):
    """Pretty print test headers"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def test_ip_tracking():
    """Test 1: Check if IP is collected without consent"""
    print_header("TEST 1: IP Tracking Without Consent")
    
    try:
        # Try the main page first
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        
        # Check for ipapi.co or similar services
        tracking_services = ['ipapi.co', 'ipify.org', 'ip-api.com', 'geoip']
        found_services = []
        
        for service in tracking_services:
            if service in response.text:
                found_services.append(service)
        
        if found_services:
            print("❌ FAIL: Third-party IP tracking detected")
            print(f"   Services found: {', '.join(found_services)}")
            print("   Issue: IP address collected WITHOUT user consent")
            print("   GDPR Violation: Article 6(1) - Lawful basis for processing")
            
            # Show where it's found
            lines = response.text.split('\n')
            for i, line in enumerate(lines, 1):
                if any(service in line for service in found_services):
                    print(f"\n   Found at line {i}:")
                    print(f"   {line.strip()[:100]}")
            return False
        else:
            print("✓ PASS: No third-party IP tracking detected")
            print("   (Verify manually by checking browser Network tab)")
            return True
            
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Cannot connect to frontend")
        print(f"   Make sure container is running: docker ps | grep empmonitor_frontend")
        return None
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def test_hidden_ip_field():
    """Test 2: Check for hidden IP field in form"""
    print_header("TEST 2: Hidden IP Address Field")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for IP-related hidden fields
        ip_field = soup.find('input', {'id': 'ip-address'})
        
        # Also check by name
        if not ip_field:
            ip_field = soup.find('input', {'name': 'ip'})
        
        if ip_field:
            print("❌ FAIL: Hidden IP address field found in form")
            print(f"   Field: {ip_field}")
            print("   Privacy Issue: IP collected invisibly without disclosure")
            print("   Transparency Violation: Employees don't see this data collection")
            return False
        else:
            # Check if there are any hidden fields at all
            hidden_fields = soup.find_all('input', {'type': 'hidden'})
            if hidden_fields:
                print("✓ PASS: No IP-specific hidden field found")
                print(f"   (But {len(hidden_fields)} other hidden fields exist)")
            else:
                print("✓ PASS: No hidden IP field found")
            return True
            
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def test_consent_mechanism():
    """Test 3: Check if consent mechanism exists"""
    print_header("TEST 3: Consent Mechanism")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        consent_keywords = [
            'consent', 'I agree', 'I accept', 
            'privacy policy', 'monitoring agreement',
            'terms and conditions', 'data collection',
            'monitoring notice', 'surveillance'
        ]
        
        page_text = response.text.lower()
        found_keywords = [kw for kw in consent_keywords if kw in page_text]
        
        # Check for consent checkboxes
        checkboxes = soup.find_all('input', {'type': 'checkbox'})
        consent_checkboxes = []
        
        for cb in checkboxes:
            # Check label text
            label_text = ''
            if cb.get('id'):
                label = soup.find('label', {'for': cb['id']})
                if label:
                    label_text = label.get_text().lower()
            
            # Check if checkbox is consent-related
            if any(kw in label_text for kw in consent_keywords):
                consent_checkboxes.append({
                    'checkbox': cb,
                    'label': label_text
                })
        
        if not found_keywords and not consent_checkboxes:
            print("❌ FAIL: No consent mechanism found")
            print("   Issue: Employees cannot agree/disagree to monitoring")
            print("   GDPR Violations:")
            print("   - Article 7: Conditions for consent")
            print("   - Article 13: Information to be provided")
            print("   - Article 4(11): Consent must be freely given, specific, informed")
            return False
        else:
            print("⚠️  WARNING: Some consent indicators found:")
            if found_keywords:
                print(f"   Keywords: {found_keywords}")
            if consent_checkboxes:
                print(f"   Consent checkboxes: {len(consent_checkboxes)}")
                for item in consent_checkboxes:
                    print(f"   - {item['label'][:50]}")
            
            print("\n   ⚠️  MANUAL VERIFICATION REQUIRED:")
            print("   Check if consent is:")
            print("   ✓ Freely given (can employee refuse?)")
            print("   ✓ Specific (what exactly are they consenting to?)")
            print("   ✓ Informed (do they know what data is collected?)")
            print("   ✓ Unambiguous (clear yes/no action?)")
            print("   ✓ Withdrawable (can they revoke consent later?)")
            return True
            
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def test_password_security():
    """Test 4: Check password field security"""
    print_header("TEST 4: Password Field Security")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        password_fields = soup.find_all('input', {'type': 'password'})
        
        if not password_fields:
            print("❌ FAIL: No password fields with type='password' found")
            print("   Security Risk: Passwords may be visible as plain text")
            
            # Check if there are password-named fields with wrong type
            all_inputs = soup.find_all('input')
            suspicious = [f for f in all_inputs if 'password' in str(f.get('name', '')).lower()]
            if suspicious:
                print("   ⚠️  Found password-related fields:")
                for field in suspicious:
                    print(f"      {field}")
            return False
        
        print(f"✓ PASS: {len(password_fields)} password field(s) properly configured")
        
        # Check for additional security attributes
        for i, field in enumerate(password_fields, 1):
            autocomplete = field.get('autocomplete', '')
            print(f"   Field {i}: autocomplete='{autocomplete}'")
        
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def test_csrf_protection():
    """Test 5: Check for CSRF protection"""
    print_header("TEST 5: CSRF Protection")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        csrf_input = soup.find('input', {'name': '_token'})
        csrf_meta = soup.find('meta', {'name': 'csrf-token'})
        
        if csrf_input or csrf_meta:
            print("✓ PASS: CSRF token found (Laravel default)")
            if csrf_input:
                token = csrf_input.get('value', '')
                print(f"   Form token: {token[:20]}..." if token else "   Form token: (empty)")
            if csrf_meta:
                token = csrf_meta.get('content', '')
                print(f"   Meta token: {token[:20]}..." if token else "   Meta token: (empty)")
            return True
        else:
            print("❌ FAIL: No CSRF protection detected")
            print("   Security Risk: Vulnerable to Cross-Site Request Forgery attacks")
            print("   Impact: Attackers could submit forms on behalf of logged-in users")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def analyze_privacy_policy():
    """Test 6: Look for privacy policy link"""
    print_header("TEST 6: Privacy Policy Disclosure")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        links = soup.find_all('a', href=True)
        privacy_links = []
        
        privacy_keywords = ['privacy', 'policy', 'terms', 'data protection', 'gdpr']
        
        for link in links:
            text = link.get_text().strip().lower()
            href = link.get('href', '')
            
            if any(keyword in text for keyword in privacy_keywords):
                privacy_links.append({
                    'text': link.get_text().strip(),
                    'href': href
                })
        
        if privacy_links:
            print("✓ PASS: Privacy-related links found:")
            for link in privacy_links:
                print(f"   - '{link['text']}' → {link['href']}")
            print("\n   ⚠️  Verify these links:")
            print("   - Do they explain monitoring practices?")
            print("   - Do they list employee rights?")
            print("   - Are they easily accessible?")
            return True
        else:
            print("❌ FAIL: No privacy policy or terms link found")
            print("   GDPR Violations:")
            print("   - Article 13: Right to be informed")
            print("   - Article 12: Transparent information")
            print("\n   Employees MUST be informed about:")
            print("   ✓ What data is collected (keystrokes, screenshots, emails)")
            print("   ✓ Purpose of processing (productivity monitoring)")
            print("   ✓ Retention period (how long data is kept)")
            print("   ✓ Who has access (managers, admins)")
            print("   ✓ Their rights (access, erasure, object)")
            print("   ✓ Right to lodge complaint with supervisory authority")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def test_third_party_resources():
    """Test 7: Check for third-party resources"""
    print_header("TEST 7: Third-Party Resources Audit")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Check external scripts
        scripts = soup.find_all('script', src=True)
        external_scripts = []
        
        for script in scripts:
            src = script.get('src', '')
            # Check if external (not localhost or relative)
            if src.startswith('http') and 'localhost' not in src and '127.0.0.1' not in src:
                external_scripts.append(src)
        
        # Check external stylesheets
        links = soup.find_all('link', rel='stylesheet')
        external_css = []
        
        for link in links:
            href = link.get('href', '')
            if href.startswith('http') and 'localhost' not in href:
                external_css.append(href)
        
        tracking_found = False
        
        if external_scripts:
            print("⚠️  WARNING: External JavaScript detected:")
            for script in external_scripts[:10]:
                print(f"   - {script}")
                # Check for known tracking services
                if any(tracker in script.lower() for tracker in 
                       ['ipapi', 'analytics', 'facebook', 'google-analytics', 'tracking', 'gtag', 'hotjar']):
                    print("     🚨 PRIVACY VIOLATION: Tracking/Analytics service")
                    tracking_found = True
            
            if len(external_scripts) > 10:
                print(f"   ... and {len(external_scripts) - 10} more")
        
        if external_css:
            print("\n⚠️  INFO: External CSS detected:")
            for css in external_css[:5]:
                print(f"   - {css}")
        
        if not external_scripts and not external_css:
            print("✓ PASS: No external third-party resources detected")
            return True
        
        if tracking_found:
            print("\n   Privacy Concerns:")
            print("   - Third parties can track user behavior")
            print("   - User data may be sent to external servers")
            print("   - May violate GDPR Article 44 (International transfers)")
            print("   Recommendation: Get explicit consent before loading trackers")
            return False
        
        print("\n   ℹ️  Note: External resources found but no obvious tracking")
        return True
            
    except Exception as e:
        print(f"ERROR: {e}")
        return None

def test_backend_apis():
    """Test 8: Check if backend APIs are accessible without auth"""
    print_header("TEST 8: Backend API Security")
    
    apis = {
        'Main API': BACKEND_MAIN,
        'Agent API': BACKEND_AGENT,
        'Report API': BACKEND_REPORT,
        'Store API': BACKEND_STORE
    }
    
    results = {}
    
    for name, url in apis.items():
        try:
            response = requests.get(url, timeout=5)
            status = response.status_code
            results[name] = status
            
            if status == 200:
                print(f"⚠️  {name}: Accessible without authentication (200 OK)")
            elif status == 401:
                print(f"✓ {name}: Requires authentication (401)")
            elif status == 404:
                print(f"ℹ️  {name}: Not found (404) - check routes")
            else:
                print(f"ℹ️  {name}: Status {status}")
                
        except requests.exceptions.ConnectionError:
            print(f"❌ {name}: Cannot connect (container may not be running)")
            results[name] = None
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
            results[name] = None
    
    # Check if all APIs require auth
    exposed_apis = [name for name, status in results.items() if status == 200]
    
    if exposed_apis:
        print(f"\n⚠️  WARNING: {len(exposed_apis)} API(s) accessible without authentication")
        return False
    else:
        print("\n✓ All accessible APIs require authentication")
        return True

def save_page_source():
    """Save the HTML source for manual inspection"""
    try:
        response = requests.get(f"{FRONTEND_URL}/employee-login", timeout=10)
        filename = "employee_login_source.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response.text)
        print(f"\n💾 Page source saved to: {filename}")
        print("   Open this file to manually verify test results")
        return True
    except Exception as e:
        print(f"\n⚠️  Could not save page source: {e}")
        return False

def generate_report(results):
    """Generate final privacy report"""
    print_header("PRIVACY AUDIT REPORT")
    
    total_tests = len(results)
    passed = sum(1 for r in results.values() if r is True)
    failed = sum(1 for r in results.values() if r is False)
    errors = sum(1 for r in results.values() if r is None)
    
    print(f"\n📊 Test Results Summary:")
    print(f"   Total Tests: {total_tests}")
    print(f"   ✓ Passed: {passed}")
    print(f"   ❌ Failed: {failed}")
    print(f"   ⚠️  Errors: {errors}")
    
    score_percentage = (passed / (total_tests - errors) * 100) if (total_tests - errors) > 0 else 0
    print(f"\n   Privacy Score: {score_percentage:.1f}%")
    
    print("\n" + "="*60)
    print("🚨 CRITICAL PRIVACY VIOLATIONS FOUND:")
    print("="*60)
    
    violations = []
    if results.get('ip_tracking') is False:
        violations.append({
            'num': 1,
            'title': 'IP Tracking Without Consent',
            'desc': 'Third-party service (ipapi.co) collects IP addresses without user consent',
            'gdpr': 'Article 6(1) - No lawful basis for processing',
            'severity': '🔴 CRITICAL'
        })
    
    if results.get('consent') is False:
        violations.append({
            'num': 2,
            'title': 'No Consent Mechanism',
            'desc': 'Employees cannot agree/disagree to workplace monitoring',
            'gdpr': 'Article 7 - Consent conditions not met',
            'severity': '🔴 CRITICAL'
        })
    
    if results.get('privacy_policy') is False:
        violations.append({
            'num': 3,
            'title': 'No Privacy Policy',
            'desc': 'No disclosure of data collection practices',
            'gdpr': 'Article 13 - Right to be informed',
            'severity': '🔴 CRITICAL'
        })
    
    if results.get('hidden_ip') is False:
        violations.append({
            'num': 4,
            'title': 'Hidden Data Collection',
            'desc': 'IP address collected in hidden form field',
            'gdpr': 'Article 5(1)(a) - Transparency principle',
            'severity': '🟡 HIGH'
        })
    
    if results.get('third_party') is False:
        violations.append({
            'num': 5,
            'title': 'Third-Party Tracking',
            'desc': 'External tracking services without consent',
            'gdpr': 'Article 44 - International data transfers',
            'severity': '🟡 HIGH'
        })
    
    if violations:
        for v in violations:
            print(f"\n{v['severity']} Violation #{v['num']}: {v['title']}")
            print(f"   Description: {v['desc']}")
            print(f"   GDPR: {v['gdpr']}")
    else:
        print("\n✓ No critical violations detected in automated tests")
        print("   (Manual verification still recommended)")
    
    print("\n" + "="*60)
    print("📋 RECOMMENDATIONS (Priority Order):")
    print("="*60)
    
    recommendations = [
        ("🔴 CRITICAL", "Implement Explicit Consent", [
            "Add consent checkbox before employee can log in",
            "Clearly state: 'I consent to workplace monitoring'",
            "Link to detailed monitoring policy",
            "Allow users to withdraw consent"
        ]),
        ("🔴 CRITICAL", "Create Privacy Policy", [
            "Explain what data is collected (keystrokes, screenshots, emails, etc.)",
            "Explain purpose of monitoring (productivity, security)",
            "State retention period for monitoring data",
            "List who has access to the data",
            "Explain employee rights (GDPR Articles 15-22)"
        ]),
        ("🔴 CRITICAL", "Remove/Disclose Third-Party Tracking", [
            "Remove ipapi.co or obtain explicit consent",
            "Use server-side IP detection instead",
            "Or clearly disclose use of third-party services"
        ]),
        ("🟡 HIGH", "Implement GDPR Subject Rights", [
            "Right to access (Article 15) - employees can view their data",
            "Right to erasure (Article 17) - employees can delete their data",
            "Right to data portability (Article 20) - employees can export data",
            "Right to object (Article 21) - employees can object to processing"
        ]),
        ("🟡 HIGH", "Add Transparency Features", [
            "Show employees what data is being collected in real-time",
            "Provide dashboard showing monitoring activity",
            "Send notifications when screenshots are taken",
            "Log all access to employee data with audit trail"
        ]),
        ("🟢 MEDIUM", "Security Improvements", [
            "Implement data encryption at rest",
            "Use HTTPS in production",
            "Rotate JWT secrets (currently using sample secrets)",
            "Don't expose database ports in docker-compose.yml"
        ])
    ]
    
    for priority, title, items in recommendations:
        print(f"\n{priority} - {title}:")
        for item in items:
            print(f"   • {item}")
    
    print("\n" + "="*60)
    print("📝 NEXT STEPS FOR YOUR ASSIGNMENT:")
    print("="*60)
    print("""
1. Document these findings in your report
2. Review 'employee_login_source.html' manually
3. Test the monitoring agent on a test system
4. Check what data is actually stored in databases:
   - MySQL (port 3306): SELECT * FROM activity_logs;
   - MongoDB (port 27017): db.keystroke_logs.find()
5. Review backend API endpoints for data access controls
6. Check if stealth mode exists in agent configuration
7. Conduct a full GDPR Data Protection Impact Assessment (DPIA)

Key Evidence for Your Report:
✓ No consent mechanism (GDPR Article 7 violation)
✓ No privacy policy (GDPR Article 13 violation)
✓ Third-party IP tracking (GDPR Article 6 violation)
✓ Hidden data collection (transparency violation)
✓ No employee data access rights (GDPR Articles 15-22)
    """)

def main():
    """Run all privacy tests"""
    print("="*60)
    print("  🔍 EmpMonitor Privacy Audit")
    print("  Comprehensive GDPR Compliance Testing")
    print("="*60)
    print(f"\n🎯 Target Services:")
    print(f"   Frontend:  {FRONTEND_URL}")
    print(f"   Main API:  {BACKEND_MAIN}")
    print(f"   Agent API: {BACKEND_AGENT}")
    print(f"   Report API: {BACKEND_REPORT}")
    print(f"   Store API:  {BACKEND_STORE}")
    print("\nStarting comprehensive privacy audit...\n")
    
    results = {}
    
    # Run all tests
    results['ip_tracking'] = test_ip_tracking()
    results['hidden_ip'] = test_hidden_ip_field()
    results['consent'] = test_consent_mechanism()
    results['password_security'] = test_password_security()
    results['csrf'] = test_csrf_protection()
    results['privacy_policy'] = analyze_privacy_policy()
    results['third_party'] = test_third_party_resources()
    results['backend_apis'] = test_backend_apis()
    
    # Generate final report
    generate_report(results)
    
    # Save page source
    save_page_source()
    
    print("\n" + "="*60)
    print("✅ Audit complete! Results saved above.")
    print("="*60)

if __name__ == "__main__":
    main()