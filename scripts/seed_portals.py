import yaml

from db.session import SessionLocal
from db.models.portal import Portal


def main():
    with open("config/portals.yaml", "r") as file:
        data = yaml.safe_load(file)

    db = SessionLocal()

    try:
        for item in data["portals"]:
            existing_portal = (
                db.query(Portal)
                .filter(Portal.state_code == item["state_code"])
                .first()
            )

            if not existing_portal:
                portal = Portal(
                    state_name=item["state_name"],
                    state_code=item["state_code"],
                    portal_name=item["portal_name"],
                    portal_type=item["portal_type"],
                    base_url=item["base_url"],
                )
                db.add(portal)

        db.commit()
        print("Portals seeded successfully.")

    except Exception as e:
        db.rollback()
        print(f"Error seeding portals: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    main()