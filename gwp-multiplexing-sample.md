# GWP Multiplexing Sample

This sample demonstrates how to display multiple cameras simultaneously over a single WebSocket connection using GWP's multiplexing feature. This is ideal for multi-camera grids, video walls, and surveillance dashboards.

## Download Sample Application

**[View HTML source code](https://raw.githubusercontent.com/wiki/Genetec/DAP/samples/gwp-multiplexing.html)** - Copy the code or use your browser's "Save As" to download and run locally.

## What is Multiplexing?

**Multiplexing** allows multiple GWP players to share a single WebSocket connection to the Media Gateway instead of creating one connection per player. This provides:

- **Reduced Connection Overhead** - Only one WebSocket instead of N connections
- **Better Performance** - Lower network and server resource usage
- **Scalability** - Handle more simultaneous cameras
- **Simplified Management** - One shared service manages all streams

## Sample Features

- **Flexible Grid Layouts** - 2x2 (4 cameras), 3x3 (9 cameras), or 4x4 (16 cameras)
- **Shared WebSocket** - All cameras use one connection via `buildMediaGatewayService()`
- **Individual Control** - Each player can be controlled independently
- **Dynamic Camera Configuration** - Add/remove cameras by GUID
- **Visual Status Indicators** - See connection status for each camera
- **Real-time Statistics** - Monitor connections, active players, and streaming count

## Key Implementation

Use this section to build the shared service and wire the sample together.

### 1. Create Shared Service

Create one Media Gateway service that all players will share:

```javascript
const mediaGatewayService = await gwp.buildMediaGatewayService(
  `https://${mediaGateway}/media`,
  getToken
);
```

### 2. Build Individual Players

Each camera gets its own player instance:

```javascript
const player = gwp.buildPlayer(containerElement);
```

### 3. Start with Shared Service

Use `startWithService()` instead of `start()` to connect through the shared service:

```javascript
await player.startWithService(cameraGuid, mediaGatewayService);
player.playLive();
```

### 4. Independent Control

Each player can be controlled independently despite sharing the connection:

```javascript
player1.playLive();
player2.pause();
player3.seek(timestamp);
```

## Benefits vs. Individual Connections

| Feature | Multiplexing | Individual Connections |
|---------|--------------|----------------------|
| WebSocket Connections | 1 (shared) | N (one per player) |
| Network Overhead | Low | High (N connections) |
| Media Gateway Load | Lower | Higher |
| Scalability | Better (more cameras) | Limited by connection count |
| Failure Impact | All players affected | Only failed player affected |
| Setup Complexity | Slightly more complex | Simpler |

## When to Use Multiplexing

Use these guidelines to decide whether multiplexing fits your deployment.

### Use multiplexing when
- Displaying 4+ cameras simultaneously
- Building video walls or dashboards
- Connection count is limited
- Network efficiency is important
- All cameras connect to the same Media Gateway

### Use individual connections when
- Displaying 1-3 cameras
- Cameras connect to different Media Gateways
- Isolation is critical (one failure shouldn't affect others)
- Simplicity is preferred over efficiency

## Limitations

- All players must connect to the **same Media Gateway**
- If the shared WebSocket fails, **all players** are affected
- Cannot mix `start()` and `startWithService()` on the same service
- Slightly more complex error recovery

## See also

- [Genetec Web Player Developer Guide](gwp-developer-guide): Complete GWP documentation
- [Web Player Sample Application](gwp-sample-application): Comprehensive single-player demo
- [GWP API Reference](gwp-api-reference): Full API documentation
