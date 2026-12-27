# API

The generated contract is in openapi.json. Run the local backend to access Swagger UI at /docs.

GET /api/v1/health returns the application version and read-only mode.

GET /api/v1/system/overview returns a timestamped snapshot with OS, CPU, memory, swap, disks and interfaces.

GET /api/v1/system/os returns distribution identity and separate kernel information.

GET /api/v1/system/disks and /api/v1/system/network return current mounted filesystems and interfaces.

GET /api/v1/system/block-devices returns Linux block-device inventory when lsblk is available.

GET /api/v1/docker/containers and /api/v1/applications return discovered inventory or an unavailable indication.

The /api/v1/ws/metrics WebSocket sends snapshots approximately every five seconds. It is not represented in OpenAPI and is described here for client authors.


GET /api/v1/system/services returns read-only systemd service inventory where available.

GET and PUT /api/v1/monitoring/thresholds read and update resource thresholds.

GET /api/v1/monitoring/history?hours=1 returns recorded samples for 1 to 168 hours.

GET /api/v1/monitoring/events returns up to 500 recent alert transitions.

History is stored in data/monitoring.sqlite3 by default. LanternScope_DATA_DIR can select a different directory.

## Application registry

Edit config/applications.json to group discovered containers. The default registry is empty and Docker Compose projects are grouped automatically. Use exact project or container names from the live inventory.

The following is an illustrative entry only.

    {
      "applications": [
        {
          "id": "example",
          "name": "Example application",
          "description": "Replace with your own description",
          "projects": ["replace-with-project-name"],
          "containers": []
        }
      ]
    }

IDs must be unique. Registered applications without matching containers remain visible. Health is reported only when Docker provides a health status. Invalid registry files produce an error indication.

## Docker inventory

The Docker page includes read-only container statistics, Compose projects, images, networks and volumes where the corresponding Docker commands are available. Container stop/start transitions and reported health changes are recorded in alert history. A stop event does not establish why a container stopped.

Docker inventory is sampled every 30 seconds for transitions. Resource lists are cached for up to 30 seconds.
