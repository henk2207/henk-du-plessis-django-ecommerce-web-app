# Independent Research

## 1. Python Requests

Requests is a third-party Python library that acts as an HTTP client. It lets a Python program communicate with a web server or API using familiar HTTP methods such as GET, POST, PUT, PATCH, and DELETE. The library handles details such as query-string encoding, request headers, cookies, TLS certificate checking, authentication, response decoding, and connection pooling.

A basic request looks like this:

```python
import requests

response = requests.get(
    "https://api.example.com/products",
    params={"category": "rods"},
    timeout=10,
)
response.raise_for_status()
products = response.json()
```

The URL identifies the remote resource. `params` becomes the query string, and `timeout` prevents the program from waiting forever. The response object exposes the status code, headers, raw bytes, decoded text, and a `.json()` helper. Calling `raise_for_status()` converts unsuccessful HTTP status codes into exceptions that the application can handle. For several related calls, a `requests.Session` can reuse cookies, headers, authentication, and network connections.

Good practice includes setting timeouts, checking failure status codes, validating returned data, keeping credentials out of source code, and catching connection or timeout exceptions.

Source: [Requests documentation](https://docs.python-requests.org/en/latest/)

## 2. JSON and XML

### JSON

JSON is a lightweight, text-based, language-independent format for serialising structured data. It represents objects as name-value pairs and collections as arrays. Values may be strings, numbers, booleans, null, objects, or arrays. It is common in web APIs, browser applications, configuration files, and messages exchanged between services.

Advantages:

1. It is concise, so messages are usually smaller than equivalent XML.
2. Its object and array structure maps naturally to dictionaries and lists.
3. Most modern languages provide fast built-in or standard JSON support.
4. It is easy for developers to read and write.
5. It is especially convenient for JavaScript-based clients.

Disadvantages:

1. The format has no native comments, which limits explanatory configuration.
2. JSON alone does not provide a formal schema or validation system.
3. It has fewer built-in data types; dates and binary data need conventions.
4. Duplicate object keys can be interpreted inconsistently.
5. Very large or deeply nested documents can still be difficult to inspect.

Source: [IETF RFC 8259](https://www.rfc-editor.org/info/rfc8259/)

### XML

XML is a text-based markup language for describing structured documents and data using nested elements, attributes, and namespaces. It is used for document formats, configuration, data exchange, publishing systems, SOAP services, and standards where strict schemas and namespaces matter.

Advantages:

1. Tags are descriptive and can model document-oriented information clearly.
2. XML Schema and related tools support detailed validation and data types.
3. Namespaces prevent naming conflicts when several vocabularies are combined.
4. Attributes, mixed content, and ordered elements support complex documents.
5. Mature technologies exist for querying and transforming XML, including XPath and XSLT.

Disadvantages:

1. Opening and closing tags make XML more verbose than JSON.
2. Parsing generally needs more memory and processing.
3. Namespaces and schemas add complexity for beginners.
4. Mapping XML directly to ordinary programming objects can be awkward.
5. Incorrect parser configuration can create security risks, such as external-entity attacks.

Source: [W3C XML 1.0 specification](https://www.w3.org/TR/xml/)

### When to choose each format

JSON is usually the simpler choice for web and mobile APIs with object-like data. XML remains valuable when document markup, namespaces, mature schema validation, or compatibility with an XML-based standard is required. Neither format is universally better; the surrounding system and data shape should guide the choice.

## 3. RESTful APIs

REST, or Representational State Transfer, is an architectural style for distributed hypermedia systems. A RESTful API treats important domain concepts as resources identified by URIs. Clients interact with representations of those resources through a uniform interface. With HTTP, that interface commonly uses GET to read, POST to create or initiate processing, PUT or PATCH to update, and DELETE to remove.

A request is self-contained: the server should not depend on hidden client-session state to understand it. Responses can identify whether they are cacheable. The client and server remain separate, allowing their implementations to evolve independently. REST also allows intermediaries such as caches, gateways, and proxies through its layered-system constraint. Hypermedia links can tell a client which transitions are available next.

Example:

```text
GET    /api/products/          list products
GET    /api/products/42/       retrieve product 42
POST   /api/products/          create a product
PATCH  /api/products/42/       change part of product 42
DELETE /api/products/42/       remove product 42
```

RESTful APIs are used to connect browser front ends, mobile applications, partner systems, devices, and independent services.

Advantages:

1. A uniform interface makes endpoints easier to understand.
2. Stateless requests support horizontal scaling and failure recovery.
3. Cacheable responses can reduce latency and server work.
4. Client and server implementations can evolve independently.
5. Standard HTTP infrastructure, security, monitoring, and tooling can be reused.

Disadvantages:

1. Several round trips may be needed to assemble a complex screen.
2. Over-fetching or under-fetching can occur when fixed resource representations do not match a client's exact needs.
3. Statelessness may repeat authentication and context data in requests.
4. Versioning and backward compatibility require careful design.
5. Not every HTTP API follows all REST constraints, which can make the label ambiguous.
6. Real-time streaming and highly connected query workloads may fit other approaches better.

Source: [Roy Fielding's dissertation](https://ics.uci.edu/~fielding/pubs/dissertation/fielding_dissertation_2up.pdf)
