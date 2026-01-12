# AI-DIY Admin Frontend

Simple web interface for managing tenants in the AI-DIY multi-tenant system.

## Features

- View all tenants
- Create new tenants
- Delete tenants
- See provisioning status and workspace URLs

## Deployment

This is deployed on Railway as a separate service connected to the same database as ai-diy-tenant-registry.

## Environment Variables

Required:
- `DATABASE_URL` - PostgreSQL connection string (automatically provided by Railway when linked to database)

## Local Development

```bash
railway run python3 admin_frontend.py
```

Visit http://localhost:8082
