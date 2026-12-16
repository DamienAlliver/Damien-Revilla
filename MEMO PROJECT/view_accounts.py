import sqlite3

def display_accounts():
    print("Fetching accounts from memo.db...\n")
    
    try:
        # Connect to the database
        conn = sqlite3.connect("memo.db")
        cursor = conn.cursor()
        
        # Query all users
        cursor.execute("SELECT id, username, is_guest FROM users")
        users = cursor.fetchall()
        
        if not users:
            print("No accounts found in the database.")
            return

        # Print the header
        print(f"{'ID':<5} | {'Username':<20} | {'Account Type':<15}")
        print("-" * 45)
        
        # Print each user
        for user_id, username, is_guest in users:
            account_type = "Guest Account" if is_guest else "Registered User"
            print(f"{user_id:<5} | {username:<20} | {account_type:<15}")
            
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    display_accounts()
    print("\n")
