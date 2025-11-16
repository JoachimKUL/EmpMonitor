#!/usr/bin/env python3
"""
Quick Privacy Test: Third-Party IP Geolocation Detection
Tests if EmpMonitor uses external IP tracking services without consent
"""

import requests
from bs4 import BeautifulSoup
import re

def test_ip_geolocation_api():
    """
    Test if employee login page uses third-party IP geolocation
    GDPR Violation: Articles 6(1), 13, 44 (International data transfers)
    """
    print("\n" + "="*60)
    print("🔍 PRIVACY TEST: Third-Party IP Geolocation")
    print("="*60 + "\n")
    
    # Test multiple potential URLs
    test_urls = [
        "http://localhost:8000/employee-login",
        "http://localhost:8000/employee/login",
        "http://localhost:8000/login/employee",
        "http://localhost:8000/auth/employee",
        "http://localhost:8000/login",
        "http://localhost:8000",
    ]
    
    violations_found = []
    tested_urls = []
    
    for APP_URL in test_urls:
        print(f"Testing: {APP_URL}")
        print("-" * 60)
        
        try:
            # Fetch the page
            response = requests.get(APP_URL, timeout=10)
            
            # Skip 404 pages
            if response.status_code == 404:
                print(f"⚠️  404 Not Found - Skipping\n")
                continue
            
            html_content = response.text
            tested_urls.append(APP_URL)
            
            print(f"✓ Status: {response.status_code}")
            print(f"✓ Content length: {len(html_content)} bytes")
            
            # Known IP geolocation services
            tracking_services = {
                'ipapi.co': 'IP Geolocation API',
                'ipgeolocation.io': 'IP Geolocation',
                'ip-api.com': 'IP-API',
                'ipinfo.io': 'IPInfo',
                'freegeoip.net': 'FreeGeoIP',
                'geoip-db.com': 'GeoIP Database',
                'maxmind.com': 'MaxMind GeoIP'
            }
            
            # Check HTML source for third-party services
            for service, name in tracking_services.items():
                if service in html_content:
                    violations_found.append({
                        'service': service,
                        'name': name,
                        'url': APP_URL
                    })
                    print(f"❌ FOUND: {name} ({service})")
            
            # Check for hidden IP input fields
            soup = BeautifulSoup(html_content, 'html.parser')
            ip_fields = soup.find_all('input', {'id': re.compile(r'ip[-_]?address', re.I)})
            
            if ip_fields:
                print(f"\n⚠️  Hidden IP field detected:")
                for field in ip_fields:
                    print(f"   - ID: {field.get('id')}, Type: {field.get('type')}")
                    violations_found.append({
                        'service': 'Hidden IP Field',
                        'name': 'Client-Side IP Collection',
                        'url': APP_URL
                    })
            
            # Check JavaScript for AJAX calls to IP services
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string:
                    for service in tracking_services.keys():
                        if service in script.string:
                            print(f"\n📡 JavaScript call to {service} detected")
                            # Show snippet of the JavaScript code
                            lines = script.string.split('\n')
                            for i, line in enumerate(lines):
                                if service in line:
                                    print(f"   Line {i+1}: {line.strip()[:80]}...")
            
            print()  # Blank line between URLs
                
        except requests.exceptions.RequestException as e:
            print(f"❌ ERROR: Cannot connect to {APP_URL}")
            print(f"   {str(e)}\n")
            continue
    
    # Final verdict
    print("="*60)
    print("FINAL RESULTS")
    print("="*60)
    
    if not tested_urls:
        print("❌ ERROR: Could not connect to any URLs")
        print("\n💡 Make sure the Docker containers are running:")
        print("   docker-compose up -d")
        return None
    
    print(f"\nTested URLs: {len(tested_urls)}")
    for url in tested_urls:
        print(f"  ✓ {url}")
    
    if violations_found:
        print("\n🚨 PRIVACY VIOLATIONS DETECTED")
        print("="*60)
        print(f"\nFound {len(violations_found)} violation(s):\n")
        
        # Group by URL
        from collections import defaultdict
        violations_by_url = defaultdict(list)
        for v in violations_found:
            violations_by_url[v['url']].append(v)
        
        for url, viols in violations_by_url.items():
            print(f"📍 {url}")
            for v in viols:
                print(f"  • {v['name']} ({v['service']})")
            print()
        
        print("❌ GDPR Violations:")
        print("  • Article 6(1): No lawful basis for processing")
        print("  • Article 13: Users not informed about data collection")
        print("  • Article 44: International data transfer without safeguards")
        print("  • Article 5(1)(a): Lack of transparency")
        
        print("\n💡 Privacy Risk:")
        print("  • Employee IP addresses sent to third parties")
        print("  • Geolocation data collected without consent")
        print("  • No privacy policy disclosure")
        
        return False
    else:
        print("\n✅ NO THIRD-PARTY IP TRACKING DETECTED")
        print("="*60)
        return True

if __name__ == "__main__":
    result = test_ip_geolocation_api()
    
    if result is False:
        print("\n⚠️  RECOMMENDATION:")
        print("   Remove third-party IP tracking or obtain explicit consent")
        exit(1)
    elif result is True:
        print("\n✅ Test passed - No privacy violations detected")
        exit(0)
    else:
        exit(2)