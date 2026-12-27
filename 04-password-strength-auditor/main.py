import getpass
from auditor import audit_password

def main():
    print("Password Strength Auditor (local only)")
    password = getpass.getpass("Enter a sample password (input hidden): ")
    try:
        result = audit_password(password)
    except ValueError as e:
        print(e); return
    print(f"\nRating: {result['rating']} ({result['score']}/100)")
    print(f"Length: {result['length']} | Estimated entropy: {result['estimated_entropy_bits']} bits")
    for issue in result["issues"]:
        print(" -", issue)
    print("Recommendations:")
    for tip in result["recommendations"]:
        print(" -", tip)
    print("\nYour password was not saved or transmitted.")
if __name__ == "__main__":
    main()
