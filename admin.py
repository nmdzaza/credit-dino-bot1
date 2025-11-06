#!/usr/bin/env python3
"""
Admin utility for Credit Dino bot
Update user status from command line
"""

import sqlite3
import sys
from datetime import datetime

def list_users():
    conn = sqlite3.connect('credit_dino.db')
    c = conn.cursor()
    c.execute('SELECT user_id, username, first_name, service_type, status, created_at FROM users ORDER BY created_at DESC')
    users = c.fetchall()
    conn.close()
    
    if not users:
        print("No users in database")
        return
    
    print("\n" + "="*80)
    print(f"{'User ID':<12} {'Username':<20} {'Name':<20} {'Service':<12} {'Status':<12}")
    print("="*80)
    for user in users:
        user_id, username, first_name, service_type, status, created_at = user
        username_str = f"@{username}" if username else "N/A"
        print(f"{user_id:<12} {username_str:<20} {first_name:<20} {service_type or 'N/A':<12} {status:<12}")
    print("="*80 + "\n")

def update_status(user_id, new_status):
    if new_status not in ['pending', 'in_progress', 'completed']:
        print("Error: Status must be 'pending', 'in_progress', or 'completed'")
        return False
    
    conn = sqlite3.connect('credit_dino.db')
    c = conn.cursor()
    c.execute('UPDATE users SET status = ?, updated_at = ? WHERE user_id = ?', 
              (new_status, datetime.utcnow().isoformat(), user_id))
    
    if c.rowcount == 0:
        print(f"Error: User {user_id} not found")
        conn.close()
        return False
    
    conn.commit()
    conn.close()
    print(f"✓ Updated user {user_id} status to: {new_status}")
    return True

def get_user_details(user_id):
    conn = sqlite3.connect('credit_dino.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    user = c.fetchone()
    conn.close()
    
    if not user:
        print(f"User {user_id} not found")
        return
    
    labels = ['User ID', 'Username', 'First Name', 'Service Type', 'Payment Screenshot', 
              'Form Completed', 'Authorized', 'Status', 'Created At', 'Updated At']
    
    print("\n" + "="*80)
    print(f"USER DETAILS: {user_id}")
    print("="*80)
    for label, value in zip(labels, user):
        print(f"{label:<20}: {value}")
    print("="*80 + "\n")

def main():
    if len(sys.argv) < 2:
        print("Credit Dino Bot - Admin Utility")
        print("\nUsage:")
        print("  python admin.py list                           - List all users")
        print("  python admin.py view <user_id>                 - View user details")
        print("  python admin.py update <user_id> <status>      - Update user status")
        print("\nStatus options: pending, in_progress, completed")
        print("\nExamples:")
        print("  python admin.py list")
        print("  python admin.py view 123456789")
        print("  python admin.py update 123456789 in_progress")
        return
    
    command = sys.argv[1].lower()
    
    if command == 'list':
        list_users()
    
    elif command == 'view':
        if len(sys.argv) < 3:
            print("Error: User ID required")
            print("Usage: python admin.py view <user_id>")
            return
        try:
            user_id = int(sys.argv[2])
            get_user_details(user_id)
        except ValueError:
            print("Error: User ID must be a number")
    
    elif command == 'update':
        if len(sys.argv) < 4:
            print("Error: User ID and status required")
            print("Usage: python admin.py update <user_id> <status>")
            print("Status options: pending, in_progress, completed")
            return
        try:
            user_id = int(sys.argv[2])
            status = sys.argv[3].lower()
            update_status(user_id, status)
        except ValueError:
            print("Error: User ID must be a number")
    
    else:
        print(f"Unknown command: {command}")
        print("Available commands: list, view, update")

if __name__ == '__main__':
    main()
