import sqlite3

def display_accounts(cursor):
    cursor.execute("SELECT id, username, is_guest, password FROM users")
    users = cursor.fetchall()
    
    if not users:
        print("No accounts found in the database.")
        return False

    print(f"\n{'ID':<5} | {'Username':<15} | {'Account Type':<15} | {'Password (Hashed)':<64}")
    print("-" * 105)
    
    for user_id, username, is_guest, pwd in users:
        account_type = "Guest Account" if is_guest else "Registered User"
        pwd_display = pwd if pwd else "None (Guest)"
        print(f"{user_id:<5} | {username:<15} | {account_type:<15} | {pwd_display}")
    print()
    return True

def delete_account(conn, cursor):
    if not display_accounts(cursor):
        return
        
    try:
        user_id = input("Enter the ID of the account you want to completely delete (or press Enter to cancel): ").strip()
        if not user_id.isdigit():
            print("Canceled.")
            return
            
        user_id = int(user_id)
        
        # Verify user exists
        cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        
        if not user:
            print(f"No account found with ID {user_id}.")
            return
            
        confirm = input(f"Are you sure you want to PERMANENTLY delete '{user[0]}'? All scores will be lost! (y/n): ").strip().lower()
        if confirm == 'y':
            # Delete foreign keys first to prevent database corruption
            cursor.execute("DELETE FROM progress WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM settings WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            print(f"Account '{user[0]}' has been deleted successfully.")
        else:
            print("Deletion canceled.")
            
    except sqlite3.Error as e:
        print(f"Database error: {e}")

def main():
    print("=== MEMO Account Manager ===")
    conn = sqlite3.connect("memo.db")
    cursor = conn.cursor()
    
    while True:
        print("\nOptions:")
        print("1. View all Accounts and Passwords")
        print("2. Delete an Account")
        print("3. Exit")
        
        choice = input("Select an option (1-3): ").strip()
        
        if choice == '1':
            display_accounts(cursor)
        elif choice == '2':
            delete_account(conn, cursor)
        elif choice == '3':
            print("Exiting...")
            break
        else:
            print("Invalid option. Try again.")

    conn.close()

if __name__ == "__main__":
    main()
