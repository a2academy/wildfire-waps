# Wildfire WAPS — Product Design Document

**Version:** 1.0  
**Last Updated:** March 18, 2025  
**Status:** Draft for Review

---

## Executive Summary

This document outlines the product requirements, enhancements, and design considerations for the Wildfire WAPS (Wildfire Awareness & Prevention System) application. It consolidates feature requests into a structured design with suggested improvements and review feedback.

---

## 1. Notification System

### Original Requirement
> Send notifications through email and/or text based on user preference that can be modified in settings.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Channels** | Email, SMS (text) |
| **User Control** | Per-channel opt-in/opt-out in Settings |
| **Trigger Types** | New fire in monitored area, severity change, evacuation alerts |

### Enhancements

- **Push notifications** (web and mobile) as a third channel
- **Notification frequency** options: real-time, digest (daily/weekly), or critical-only
- **Quiet hours** to suppress non-critical alerts during specified times
- **Geofencing** so users only receive alerts for fires within their configured radius

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **SMS cost** | SMS has per-message cost; consider rate limits or premium tier |
| **Deliverability** | Email may land in spam; use verified sender and proper SPF/DKIM |
| **Compliance** | Ensure CAN-SPAM, TCPA, and GDPR consent for marketing vs. transactional |
| **Testing** | Add notification preview and test-send in settings |

---

## 2. Location Settings

### Original Requirement
> Set location based on country, states, and city, or coordinates which can be adjusted in the settings.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Input Methods** | Country → State/Province → City hierarchy; or lat/long coordinates |
| **Storage** | Store both human-readable and coordinates for consistency |
| **Validation** | Geocode city names; validate coordinate ranges |

### Enhancements

- **Multiple saved locations** (e.g., home, work, cabin) with labels
- **Current location** via browser geolocation (with explicit consent)
- **Map picker** to set location by clicking on the map
- **Timezone** auto-derived from location for time-based features

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Privacy** | Make location storage optional; explain why it’s needed |
| **Accuracy** | City-level may be coarse; coordinates preferred for alerts |
| **Internationalization** | Support non-US states/provinces and alternate address formats |

---

## 3. Professional Website Design

### Original Requirement
> Make the website look more professional.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Scope** | Layout, typography, color, spacing, responsiveness |
| **Tone** | Trustworthy, clear, accessible |

### Enhancements

- **Design system** with tokens for colors, typography, spacing, and components
- **Accessibility** (WCAG 2.1 AA): contrast, focus states, screen reader support
- **Loading states** and skeletons for async content
- **Error states** with clear messaging and recovery actions
- **Responsive design** for mobile, tablet, and desktop
- **Dark mode** for low-light use

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Brand** | Define logo, tagline, and voice for consistency |
| **Performance** | Optimize images, lazy-load, and minimize layout shift |
| **Consistency** | Apply design system across all pages and flows |

---

## 4. Invitation Links

### Original Requirement
> Add invitation links to send to friends.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Generation** | Unique, shareable links per user |
| **Sharing** | Copy link, email, or social share |
| **Tracking** | Optional analytics on referral signups |

### Enhancements

- **Referral program** with optional incentives (e.g., badges, early access)
- **Expiring links** for security (e.g., 7-day validity)
- **Pre-filled context** (e.g., “Check fires near [City]”) in share message
- **Share to specific platform** (WhatsApp, Twitter, etc.) with pre-filled text

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Abuse** | Rate-limit link generation; monitor for spam |
| **Attribution** | Decide if referral source affects analytics or incentives |
| **Privacy** | Don’t expose personal data in URLs |

---

## 5. Interactive Fire Map

### Original Requirement
> Add a map with the recent fires that are represented with different size or colored symbols to show severity.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Map Provider** | Leaflet, Mapbox, or Google Maps |
| **Symbols** | Size and/or color by severity (e.g., heat scale) |
| **Data** | Recent/active fires from authoritative sources |

### Enhancements

- **Clustering** for zoomed-out view to avoid overlap
- **Click for details** (name, size, containment, last update)
- **Time slider** to view fires over time
- **Layers** for smoke, evacuation zones, weather
- **Legend** explaining symbol size and color
- **Export** map view as image or share link

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Data freshness** | Define update frequency and source reliability |
| **Severity definition** | Align with NIFC/Cal Fire or local standards |
| **Performance** | Use clustering and lazy-loading for large datasets |

---

## 6. Search & Filter

### Original Requirement
> Make it possible to search/filter through fires on the map based on location, time, severity, name, or status.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Filters** | Location, time range, severity, name, status |
| **UI** | Filter panel or modal; clear/reset |
| **Behavior** | Filters apply to map and any list views |

### Enhancements

- **Saved filters** (e.g., “Fires in my area this week”)
- **Full-text search** on fire name and incident ID
- **Combined filters** with AND/OR logic
- **URL state** so filters are shareable via link
- **Filter presets** (e.g., “Critical only”, “Last 24 hours”)

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Performance** | Index and paginate for large result sets |
| **UX** | Show active filter count and one-click clear |
| **Mobile** | Collapsible filter panel for small screens |

---

## 7. Data Visualization & Patterns

### Original Requirement
> Add pictures or graphs to try to see patterns in the wildfires.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Purpose** | Identify trends and patterns |
| **Audience** | General users and researchers |

### Enhancements

- **Time-series charts** (fires over time, acres burned)
- **Severity distribution** (pie/bar by severity)
- **Geographic heat maps** (fire density by region)
- **Seasonal patterns** (monthly or yearly comparison)
- **Cause breakdown** (human vs. lightning, etc.)
- **Correlation views** (e.g., drought, temperature)
- **Export** charts as PNG/CSV for reports

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Data quality** | Ensure consistent, cleaned data for analysis |
| **Interpretation** | Add short explanations to avoid misuse |
| **Performance** | Pre-aggregate for large datasets |

---

## 8. About Page

### Original Requirement
> Add to "About" page to make it more professional.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Content** | Mission, team, data sources, contact |

### Enhancements

- **Mission & vision** — why the project exists
- **Data sources** — NIFC, Cal Fire, InciWeb, etc., with links
- **Team/contributors** — optional bios and roles
- **Roadmap** — high-level upcoming features
- **FAQ** — common questions and answers
- **Contact** — support, partnerships, press
- **Legal** — Terms of Service, Privacy Policy, data usage

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Trust** | Data sources and methodology build credibility |
| **Maintenance** | Keep roadmap and team info up to date |
| **Accessibility** | Ensure About content is readable and navigable |

---

## 9. Donation Support

### Original Requirement
> Add a choice to donate to support the project.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Purpose** | Sustain development and hosting |
| **Methods** | Stripe, PayPal, or similar |

### Enhancements

- **One-time and recurring** donations
- **Suggested amounts** with clear impact (e.g., “$10 = 1 month of alerts”)
- **Transparency** — how funds are used (hosting, data, development)
- **Thank-you flow** — confirmation and optional receipt
- **Donor recognition** — optional list or badge (with consent)
- **Tax receipts** — if applicable for 501(c)(3) status

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Compliance** | Follow PCI-DSS for payment handling; use hosted checkout |
| **Trust** | Clear use of funds and optional financial transparency |
| **UX** | Donation should be optional; avoid blocking core features |

---

## 10. Fire Reporting (User-Generated)

### Original Requirement
> Add a page to report a fire that will be double checked by other sources before getting displayed on map.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Flow** | User submits → review → verification → display or reject |
| **Verification** | Cross-check with official sources |
| **Display** | Distinct styling for user-reported vs. official |

### Enhancements

- **Structured form** — location, description, optional photo
- **Location picker** — map or address for accuracy
- **Submission confirmation** — “Report received, under review”
- **Status tracking** — “Pending”, “Verified”, “Duplicate”, “Rejected”
- **Moderation queue** — admin dashboard for review
- **Duplicate detection** — match against existing incidents
- **Rate limiting** — prevent spam and abuse

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Liability** | Clear disclaimers; user reports are unverified until confirmed |
| **Response time** | Define SLA for review (e.g., within 24 hours) |
| **Abuse** | Require account, rate-limit, and flag suspicious reports |
| **Verification** | Define sources and process (e.g., InciWeb, local dispatch) |

---

## 11. Username Validation

### Original Requirement
> Username cannot be less than 3 letters, and you cannot create a username that already exists.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Min length** | 3 characters |
| **Uniqueness** | Check against existing usernames |
| **Character set** | Define allowed characters (e.g., alphanumeric, underscore) |

### Enhancements

- **Max length** (e.g., 20–30 characters)
- **Character rules** — alphanumeric + underscore; no leading/trailing spaces
- **Reserved names** — block admin, support, system, etc.
- **Real-time validation** during registration
- **Case-insensitive uniqueness** (e.g., “User” and “user” treated as same)
- **Profanity filter** — block offensive usernames

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Timing** | Check uniqueness at submit; avoid excessive live checks |
| **Security** | Don’t reveal whether a username exists (enumerate accounts) |
| **i18n** | Consider Unicode if supporting non-Latin scripts |

---

## 12. Forgot Password

### Original Requirement
> Add a forgot password option.

### Design Specification

| Attribute | Details |
|-----------|---------|
| **Flow** | Enter email → send reset link → set new password |
| **Security** | Time-limited, single-use tokens |

### Enhancements

- **Rate limiting** on reset requests (e.g., 3 per hour per email)
- **No user enumeration** — same message for valid/invalid email
- **Token expiry** (e.g., 1 hour)
- **Password requirements** — min length, complexity, no common passwords
- **Confirmation** — “If an account exists, you’ll receive an email”
- **Audit log** — record password reset attempts

### Review Feedback

| Consideration | Notes |
|---------------|-------|
| **Security** | Use cryptographically secure tokens; invalidate on use |
| **UX** | Clear instructions and success/error states |
| **Abuse** | Rate limiting and optional CAPTCHA for suspicious traffic |

---

## Prioritization Matrix

| Priority | Feature | Rationale |
|----------|---------|-----------|
| **P0** | Forgot password, Username validation | Core auth; blocks basic usage |
| **P0** | Location settings, Notifications | Core value proposition |
| **P1** | Fire map, Search/filter | Primary user interaction |
| **P1** | Professional design | Trust and adoption |
| **P2** | Fire reporting, Data visualizations | Differentiators |
| **P2** | About page, Donation | Sustainability and credibility |
| **P3** | Invitation links | Growth; can follow later |

---

## Technical Considerations

### Data Sources
- **NIFC** (National Interagency Fire Center)
- **InciWeb** (Incident Information System)
- **Cal Fire** (California)
- **State/regional agencies** as needed

### Security
- HTTPS everywhere
- Secure auth (e.g., bcrypt/Argon2 for passwords)
- Input validation and sanitization
- Rate limiting on sensitive endpoints
- CORS and CSP headers

### Scalability
- Caching for map and list data
- CDN for static assets
- Database indexing for search/filter
- Background jobs for notifications and verification

---

## Open Questions

1. **Mobile app** — Web-first or native apps?
2. **Offline support** — Cache map/data for low-connectivity areas?
3. **Multi-language** — Which languages in v1?
4. **Data licensing** — Terms for using official fire data?
5. **Moderation** — Who reviews user-reported fires and at what capacity?

---

## Appendix: Glossary

| Term | Definition |
|------|------------|
| **Severity** | Fire intensity/risk level (e.g., low, medium, high, critical) |
| **Status** | Active, contained, controlled, out |
| **NIFC** | National Interagency Fire Center |
| **InciWeb** | Incident Information System (incident metadata) |
