#!/usr/bin/env python3
"""
Simple admin frontend for managing tenants
Run with: railway run --service ai-diy-tenant-registry python3 admin_frontend.py
Access at: http://localhost:8080
"""
import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "dev-secret-key-for-testing"

# Database URL (Railway provides this automatically)
DATABASE_URL = os.getenv("DATABASE_URL", "tenant_registry.db")

def get_connection():
    """Get database connection (SQLite or PostgreSQL)"""
    if DATABASE_URL.startswith("postgresql://"):
        import psycopg2
        import psycopg2.extras
        return psycopg2.connect(DATABASE_URL)
    else:
        # SQLite for local testing
        conn = sqlite3.connect(DATABASE_URL)
        conn.row_factory = sqlite3.Row
        return conn

def dict_from_row(row):
    """Convert database row to dict"""
    if hasattr(row, 'keys'):
        return dict(row)
    return row

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI-DIY Tenant Admin</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 40px auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 { color: #333; }
        .container {
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #4CAF50;
            color: white;
            font-weight: bold;
        }
        tr:hover { background-color: #f5f5f5; }
        .form-group {
            margin: 15px 0;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #333;
        }
        input[type="text"], input[type="email"], select {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-sizing: border-box;
        }
        button {
            background-color: #4CAF50;
            color: white;
            padding: 12px 24px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            margin: 10px 5px 10px 0;
        }
        button:hover { background-color: #45a049; }
        .delete-btn { background-color: #f44336; }
        .delete-btn:hover { background-color: #da190b; }
        .flash {
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .flash.error {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .status-badge {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
        }
        .status-pending { background-color: #fff3cd; color: #856404; }
        .status-provisioning { background-color: #cce5ff; color: #004085; }
        .status-active { background-color: #d4edda; color: #155724; }
        .status-failed { background-color: #f8d7da; color: #721c24; }
        .section { margin: 40px 0; }
        .info {
            background-color: #d1ecf1;
            color: #0c5460;
            padding: 15px;
            border-radius: 4px;
            margin: 20px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 AI-DIY Tenant Admin</h1>

        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="flash {{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        <div class="info">
            <strong>Database:</strong> {{ database_url }}<br>
            <strong>Total Tenants:</strong> {{ tenants|length }}
        </div>

        <div class="section">
            <h2>📋 Existing Tenants</h2>
            {% if tenants %}
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Slug</th>
                            <th>Owner Email</th>
                            <th>Status</th>
                            <th>Railway Project</th>
                            <th>Workspace URL</th>
                            <th>Created</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for tenant in tenants %}
                        <tr>
                            <td><strong>{{ tenant.id }}</strong></td>
                            <td>{{ tenant.slug }}</td>
                            <td>{{ tenant.owner_email }}</td>
                            <td>
                                <span class="status-badge status-{{ tenant.status|lower }}">
                                    {{ tenant.status }}
                                </span>
                            </td>
                            <td>{{ tenant.railway_project_id or '-' }}</td>
                            <td>
                                {% if tenant.workspace_url %}
                                    <a href="{{ tenant.workspace_url }}" target="_blank">🔗 Open</a>
                                {% else %}
                                    -
                                {% endif %}
                            </td>
                            <td>{{ tenant.created_at }}</td>
                            <td>
                                <form method="POST" action="{{ url_for('delete_tenant', tenant_id=tenant.id) }}" style="display: inline;">
                                    <button type="submit" class="delete-btn" onclick="return confirm('Delete tenant {{ tenant.slug }}?')">Delete</button>
                                </form>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            {% else %}
                <p>No tenants found. Create one below.</p>
            {% endif %}
        </div>

        <div class="section">
            <h2>➕ Create New Tenant</h2>
            <form method="POST" action="{{ url_for('create_tenant') }}">
                <div class="form-group">
                    <label for="slug">Tenant Slug (e.g., test-deploy-2026):</label>
                    <input type="text" id="slug" name="slug" required
                           pattern="[a-z0-9-]+"
                           placeholder="test-deploy-2026">
                </div>

                <div class="form-group">
                    <label for="owner_email">Owner Email:</label>
                    <input type="email" id="owner_email" name="owner_email" required
                           placeholder="user@example.com">
                </div>

                <div class="form-group">
                    <label for="status">Initial Status:</label>
                    <select id="status" name="status">
                        <option value="PENDING">PENDING (ready for provisioning)</option>
                        <option value="PROVISIONING">PROVISIONING</option>
                        <option value="ACTIVE">ACTIVE</option>
                        <option value="FAILED">FAILED</option>
                    </select>
                </div>

                <button type="submit">Create Tenant</button>
            </form>
        </div>

        <div class="section">
            <h2>🔄 Provision Existing Tenant</h2>
            <p>To provision a tenant, update <code>run_provision.py</code> with the tenant ID and run:</p>
            <pre style="background: #f5f5f5; padding: 15px; border-radius: 4px;">cd /Users/ralph/AI-DIY/ai-diy-tenant-registry
python3 run_provision.py</pre>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    """Show all tenants"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, slug, owner_email, status, railway_project_id,
               railway_service_id, workspace_url, created_at, updated_at
        FROM tenants
        ORDER BY created_at DESC
    """)

    tenants = [dict_from_row(row) for row in cursor.fetchall()]
    conn.close()

    return render_template_string(
        HTML_TEMPLATE,
        tenants=tenants,
        database_url=DATABASE_URL.split('@')[-1] if '@' in DATABASE_URL else DATABASE_URL
    )

@app.route('/create', methods=['POST'])
def create_tenant():
    """Create a new tenant"""
    slug = request.form.get('slug', '').strip().lower()
    owner_email = request.form.get('owner_email', '').strip()
    status = request.form.get('status', 'PENDING')

    if not slug or not owner_email:
        flash('Slug and email are required', 'error')
        return redirect(url_for('index'))

    # Validate slug format
    if not all(c.isalnum() or c == '-' for c in slug):
        flash('Slug must contain only lowercase letters, numbers, and hyphens', 'error')
        return redirect(url_for('index'))

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Check if slug already exists
        cursor.execute("SELECT id FROM tenants WHERE slug = ?", (slug,))
        if cursor.fetchone():
            flash(f'Tenant with slug "{slug}" already exists', 'error')
            return redirect(url_for('index'))

        # Insert new tenant
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO tenants (slug, owner_email, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (slug, owner_email, status, now, now))

        conn.commit()
        tenant_id = cursor.lastrowid

        flash(f'✅ Created tenant "{slug}" with ID {tenant_id}. Status: {status}', 'success')
    except Exception as e:
        flash(f'Error creating tenant: {str(e)}', 'error')
    finally:
        conn.close()

    return redirect(url_for('index'))

@app.route('/delete/<int:tenant_id>', methods=['POST'])
def delete_tenant(tenant_id):
    """Delete a tenant"""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Get tenant info first
        cursor.execute("SELECT slug FROM tenants WHERE id = ?", (tenant_id,))
        tenant = cursor.fetchone()

        if not tenant:
            flash(f'Tenant ID {tenant_id} not found', 'error')
            return redirect(url_for('index'))

        slug = dict_from_row(tenant)['slug']

        # Delete tenant
        cursor.execute("DELETE FROM tenants WHERE id = ?", (tenant_id,))
        conn.commit()

        flash(f'✅ Deleted tenant "{slug}" (ID {tenant_id})', 'success')
    except Exception as e:
        flash(f'Error deleting tenant: {str(e)}', 'error')
    finally:
        conn.close()

    return redirect(url_for('index'))

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 AI-DIY Tenant Admin Frontend")
    print("=" * 60)
    print(f"Database: {DATABASE_URL}")
    print()
    print("Starting server at http://localhost:8082")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    app.run(host='0.0.0.0', port=8082, debug=True)
