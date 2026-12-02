from getpass import getpass
from sys import stderr

from pydantic import ValidationError

from app.db.session import SessionLocal
from app.schemas.auth import AccountDetails
from app.services.auth import EmailAlreadyRegistered, create_admin


def main() -> int:
    try:
        email = input("Admin email: ")
        password = getpass("Admin password (15–128 characters): ")
        if password != getpass("Confirm password: "):
            print("Passwords do not match.", file=stderr)
            return 1
        account = AccountDetails(email=email, password=password)
    except ValidationError:
        print("Enter a valid email and a password of 15–128 characters.", file=stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nAdmin setup canceled.", file=stderr)
        return 1

    try:
        with SessionLocal() as session:
            user = create_admin(session, account.email, account.password.get_secret_value())
    except EmailAlreadyRegistered:
        print("That email already belongs to an account. Use a new email.", file=stderr)
        return 1

    print(f"Created admin {user.email}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
