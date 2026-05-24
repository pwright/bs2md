<a id="skuppervms-network-topology"></a>
# SkupperVMS network topology

Network-topology view of SkupperVMS, covering backbone routing, access, membership, certificates, and operational state.

<a id="operator-outcomes"></a>
## Operator outcomes

<a id="connected-tenants"></a>
### Connected tenants
Stage: 4  
Depends On: [application-network](#application-network), [edge-connectivity](#edge-connectivity), [heartbeat-state](#heartbeat-state)  

The operational state where tenant/member sites are enrolled and reachable through the application network.

<a id="application-network"></a>
### Application network
Stage: 4  
Depends On: [backbone](#backbone), [member-site](#member-site), [network-credential](#network-credential), [member-invitation](#member-invitation), [certificate-lifecycle](#certificate-lifecycle)  

A tenant or external virtual application network. It is the user-facing network boundary that groups credentials, invitations, member sites, and the backbone used for connectivity.

<a id="network-observability"></a>
### Network observability
Stage: 4  
Depends On: [connected-tenants](#connected-tenants), [heartbeat-state](#heartbeat-state), [certificate-lifecycle](#certificate-lifecycle), [web-session](#web-session)  

The view of network health built from heartbeats, certificate state, sessions, and connectivity records.


<a id="core-network-model"></a>
## Core network model

<a id="backbone"></a>
### Backbone
Stage: 3  
Depends On: [tls-certificate](#tls-certificate), [owner](#owner)  

The core routing domain used to connect interior sites and support application networks.

<a id="interior-site"></a>
### Interior site
Stage: 3  
Depends On: [backbone](#backbone), [target-platform](#target-platform), [deployment-state](#deployment-state), [heartbeat-state](#heartbeat-state)  

A backbone site that participates in the core network and hosts access points for inter-router or edge connectivity.

<a id="access-point"></a>
### Backbone access point
Stage: 3  
Depends On: [interior-site](#interior-site), [tls-certificate](#tls-certificate), [access-point-type](#access-point-type)  

A reachable endpoint on an interior site. Access points are used for claims, peers, members, management, or VAN access.

<a id="inter-router-link"></a>
### Inter-router link
Stage: 3  
Depends On: [access-point](#access-point), [interior-site](#interior-site)  

A connection between an access point and another interior site, with an associated routing cost.

<a id="edge-connectivity"></a>
### Edge connectivity
Stage: 3  
Depends On: [member-site](#member-site), [access-point](#access-point), [edge-link](#edge-link)  

The connection path used by member sites to reach the backbone through access points and edge links.


<a id="membership-and-enrollment"></a>
## Membership and enrollment

<a id="member-invitation"></a>
### Member invitation
Stage: 2  
Depends On: [application-network](#application-network), [claim-access-point](#claim-access-point), [tls-certificate](#tls-certificate)  

An invitation or claim object that allows a member site to join an application network.

<a id="claim-access-point"></a>
### Claim access point
Stage: 2  
Depends On: [access-point](#access-point)  

The access point used by a member invitation during enrollment.

<a id="edge-link"></a>
### Edge link
Stage: 2  
Depends On: [member-invitation](#member-invitation), [access-point](#access-point)  

A link between a member invitation and a backbone access point, including priority information.

<a id="member-site"></a>
### Member site
Stage: 3  
Depends On: [application-network](#application-network), [member-invitation](#member-invitation), [active-access-point](#active-access-point), [target-platform](#target-platform), [heartbeat-state](#heartbeat-state)  

A site that joins an application network as a member and reports activity through heartbeat timestamps.

<a id="active-access-point"></a>
### Active access point
Stage: 2  
Depends On: [access-point](#access-point)  

The currently selected access point used by a member site.

<a id="network-credential"></a>
### Network credential
Stage: 2  
Depends On: [application-network](#application-network), [tls-certificate](#tls-certificate)  

A credential associated with an application network, usually backed by a TLS certificate.


<a id="security-and-lifecycle"></a>
## Security and lifecycle

<a id="tls-certificate"></a>
### TLS certificate
Stage: 2  
Depends On: [certificate-request](#certificate-request)  

A certificate record used by backbones, sites, access points, credentials, invitations, and controllers.

<a id="certificate-request"></a>
### Certificate request
Stage: 2  
Depends On: [certificate-issuer](#certificate-issuer), [management-controller](#management-controller)  

A request to generate or renew a certificate for a specific management, backbone, site, access, credential, invitation, or member-site resource.

<a id="certificate-issuer"></a>
### Certificate issuer chain
Stage: 1  
Depends On: [configuration](#configuration)  

The signing relationship between certificates, including root and subordinate certificate authorities.

<a id="tls-revocation"></a>
### TLS client revocation
Stage: 2  
Depends On: [tls-certificate](#tls-certificate)  

A revocation record for a client certificate, including expiration and reason.

<a id="certificate-lifecycle"></a>
### Certificate lifecycle
Stage: 3  
Depends On: [tls-certificate](#tls-certificate), [certificate-request](#certificate-request), [tls-revocation](#tls-revocation)  

The operational state of certificates across creation, renewal, expiration, and revocation.

<a id="management-controller"></a>
### Management controller
Stage: 1  
Depends On: [configuration](#configuration)  

The controller responsible for managing state, issuing requests, and coordinating resource lifecycle.


<a id="platform-and-governance"></a>
## Platform and governance

<a id="configuration"></a>
### Global configuration
Stage: 1  

The singleton configuration row containing defaults such as issuer names, certificate durations, and image references.

<a id="target-platform"></a>
### Target platform
Stage: 1  

A platform profile that provides templates for sites, TLS material, access, and links.

<a id="access-point-type"></a>
### Access point type
Stage: 1  

The classification of an access point, such as claim, peer, member, manage, or VAN.

<a id="deployment-state"></a>
### Deployment state
Stage: 1  

The readiness state of an interior site deployment.

<a id="heartbeat-state"></a>
### Heartbeat state
Stage: 1  

Activity timestamps used to determine whether a site or network is alive, stale, or disconnected.

<a id="owner"></a>
### Ownership
Stage: 1  
Depends On: [user](#user)  

User and group ownership metadata attached to managed resources.

<a id="user"></a>
### User
Stage: 1  

A person or identity known to the system, linked to an external identity provider such as Keycloak.

<a id="web-session"></a>
### Web session
Stage: 1  
Depends On: [user](#user)  

A recorded user session with start and end timestamps.



<a id="skuppervms-application-topology"></a>
# SkupperVMS application topology

Application-topology view of SkupperVMS, covering reusable blocks, interfaces, bindings, application composition, and deployment onto a Skupper application network.

<a id="user-outcomes"></a>
## User outcomes

<a id="composed-application"></a>
### Composed application
Stage: 4  
Depends On: [application](#application), [root-block](#root-block), [binding-graph](#binding-graph)  

An application assembled from reusable blocks, instance blocks, and interface bindings.

<a id="deployed-application"></a>
### Deployed application
Stage: 4  
Depends On: [composed-application](#composed-application), [deployment-target](#deployment-target), [site-data](#site-data)  

A composed application deployed onto an application network.

<a id="site-specific-config"></a>
### Site-specific config
Stage: 4  
Depends On: [deployed-application](#deployed-application), [site-data](#site-data), [member-site-context](#member-site-context)  

The generated configuration for a deployed application on a specific member site.


<a id="block-library"></a>
## Block library

<a id="block-type"></a>
### Block type
Stage: 1  
Depends On: [allocation-model](#allocation-model)  

A classification for a block, such as component, connector, ingress, egress, mixed, or top-level.

<a id="allocation-model"></a>
### Allocation model
Stage: 1  

The rule that determines whether a block is independently allocated, dependently allocated, or not allocated to a site.

<a id="interface-role"></a>
### Interface role
Stage: 1  

A semantic role for an interface, such as accept, connect, send, receive, produce, consume, request, respond, mount, or manage.

<a id="library-block"></a>
### Library block
Stage: 2  
Depends On: [block-type](#block-type), [block-body-style](#block-body-style), [interface-definition](#interface-definition), [block-config](#block-config)  

A reusable block definition. It describes a component, connector, or composite structure that can be instantiated inside an application.

<a id="block-body-style"></a>
### Block body style
Stage: 1  

Whether a block is simple or composite. Simple blocks are leaf blocks; composite blocks contain child blocks and bindings.

<a id="block-config"></a>
### Block config and body
Stage: 1  

The stored configuration, interface definitions, and body/specification for a library block.

<a id="interface-definition"></a>
### Interface definition
Stage: 2  
Depends On: [interface-role](#interface-role), [interface-polarity](#interface-polarity)  

A declared connection point on a block, including role, polarity, binding limits, and metadata.

<a id="interface-polarity"></a>
### Interface polarity
Stage: 1  

The direction of an interface, usually north or south. Bindings connect compatible opposite polarities.


<a id="application-composition"></a>
## Application composition

<a id="application"></a>
### Application
Stage: 3  
Depends On: [root-block](#root-block), [instance-block](#instance-block), [binding-graph](#binding-graph), [application-lifecycle](#application-lifecycle)  

A named application model rooted in a library block and expanded into instance blocks and bindings.

<a id="root-block"></a>
### Root block
Stage: 2  
Depends On: [library-block](#library-block)  

The top-level library block from which an application composition starts.

<a id="instance-block"></a>
### Instance block
Stage: 3  
Depends On: [application](#application), [library-block](#library-block), [instance-config](#instance-config), [instance-metadata](#instance-metadata)  

A concrete use of a library block inside an application.

<a id="instance-config"></a>
### Instance config
Stage: 1  

Configuration applied to a specific instance block.

<a id="instance-metadata"></a>
### Instance metadata
Stage: 1  

Metadata attached to a specific instance block.

<a id="binding-graph"></a>
### Binding graph
Stage: 3  
Depends On: [binding](#binding), [interface-definition](#interface-definition), [instance-block](#instance-block)  

The graph formed by bindings between instance-block interfaces.

<a id="binding"></a>
### Binding
Stage: 2  
Depends On: [north-interface](#north-interface), [south-interface](#south-interface)  

A connection between a north interface and a south interface in an application.

<a id="north-interface"></a>
### North interface
Stage: 2  
Depends On: [interface-definition](#interface-definition), [instance-block](#instance-block)  

One side of a typed binding, usually representing an offered or upward-facing capability.

<a id="south-interface"></a>
### South interface
Stage: 2  
Depends On: [interface-definition](#interface-definition), [instance-block](#instance-block)  

One side of a typed binding, usually representing a dependency or downward-facing connection.

<a id="application-lifecycle"></a>
### Application lifecycle
Stage: 1  

The build state of an application, such as created, build warnings, build errors, build complete, or deployed.


<a id="deployment-model"></a>
## Deployment model

<a id="deployment-target"></a>
### Deployment target
Stage: 2  
Depends On: [application-network-context](#application-network-context), [member-site-context](#member-site-context)  

The combination of an application network and member-site context where an application is deployed.

<a id="application-network-context"></a>
### Application network context
Stage: 1  

The network-side context needed to deploy an application onto a VAN/application network.

<a id="member-site-context"></a>
### Member site context
Stage: 1  

The site-side context needed to generate configuration for a particular member site.

<a id="deployment-record"></a>
### Deployment record
Stage: 3  
Depends On: [application](#application), [deployment-target](#deployment-target), [deployment-lifecycle](#deployment-lifecycle)  

A database record that links an application to an application network and tracks deployment lifecycle.

<a id="deployment-lifecycle"></a>
### Deployment lifecycle
Stage: 1  

The deployment state, such as created, deploy warnings, deploy errors, or deployed.

<a id="site-data"></a>
### Site data
Stage: 3  
Depends On: [deployment-record](#deployment-record), [member-site-context](#member-site-context), [rendered-config](#rendered-config)  

Generated per-site configuration for a deployed application.

<a id="rendered-config"></a>
### Rendered config
Stage: 2  
Depends On: [binding-graph](#binding-graph), [instance-block](#instance-block)  

The final generated configuration derived from instance blocks, bindings, and deployment context.


<a id="design-ideas"></a>
## Design ideas embodied in the schema

<a id="reusable-composition"></a>
### Reusable composition
Stage: 3  
Depends On: [library-block](#library-block), [root-block](#root-block), [instance-block](#instance-block)  

The idea that applications are assembled from reusable library blocks rather than hand-written deployment resources each time.

<a id="typed-connections"></a>
### Typed connections
Stage: 3  
Depends On: [interface-role](#interface-role), [interface-polarity](#interface-polarity), [binding](#binding)  

The idea that connections between components are validated through interface roles, polarity, and binding rules.

<a id="orthogonal-topologies"></a>
### Orthogonal topologies
Stage: 4  
Depends On: [composed-application](#composed-application), [deployment-target](#deployment-target)  

The separation between application topology and network topology. The application can change without redesigning the network, and the network can change without rewriting the application model.
