"""Seed the database with sample data matching the mockups."""
from app.database import get_connection
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_data():
    conn = get_connection()
    c = conn.cursor()

    # Check if already seeded
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] > 0:
        conn.close()
        return

    # --- Users ---
    client_pw = pwd_context.hash("client123")
    attorney_pw = pwd_context.hash("attorney123")

    c.execute("INSERT INTO users (email, password_hash, first_name, last_name, role) VALUES (?, ?, ?, ?, ?)",
              ("john.doe@email.com", client_pw, "John", "Doe", "client"))
    client_id = c.lastrowid

    c.execute("INSERT INTO users (email, password_hash, first_name, last_name, role) VALUES (?, ?, ?, ?, ?)",
              ("john.smith@cdladvisor.com", attorney_pw, "John", "Smith", "attorney"))
    attorney_id = c.lastrowid

    # --- Cases ---
    c.execute("""INSERT INTO cases (case_number, client_id, attorney_id, status, status_label, violation,
              jurisdiction, next_court_date, next_court_time, hearing_location, progress_percent, current_stage)
              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
              ("CDL-12345", client_id, attorney_id, "active", "Active — Defense Filed",
               "CDL Speeding — 15 Over", "Texas — Harris County",
               "April 15, 2025", "9:00 AM", "Harris County Court #4", 60, "Filed"))
    case_id = c.lastrowid

    # --- Case Steps ---
    steps = [
        ("📅", "Confirm Court Date", "Be available April 15. Your attorney appears — no action needed unless contacted.", "Apr 10, 2025", 1, 1),
        ("📁", "Upload New Documents", "Upload any new correspondence from the court or DMV immediately.", "Ongoing", 0, 2),
        ("📄", "Review Strategy Doc", "Your attorney uploaded the defense strategy. Review and confirm you understand the plan.", "Apr 5, 2025", 0, 3),
        ("📞", "Pre-Hearing Strategy Call", "15-minute call with John Smith to align strategy before the hearing.", "Apr 13, 2025 · 2:00 PM", 0, 4),
    ]
    for icon, title, desc, due, done, order in steps:
        c.execute("INSERT INTO case_steps (case_id, icon, title, description, due_date, is_done, sort_order) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (case_id, icon, title, desc, due, done, order))

    # --- Documents ---
    docs = [
        ("Citation.pdf", None, "284 KB", 0, "2025-03-10"),
        ("Defense Strategy.pdf", None, "1.2 MB", 1, "2025-03-18"),
        ("Correspondence.pdf", None, "517 KB", 0, "2025-03-22"),
    ]
    for name, path, size, is_new, uploaded in docs:
        c.execute("INSERT INTO documents (case_id, name, file_path, file_size, is_new, uploaded_at) VALUES (?, ?, ?, ?, ?, ?)",
                  (case_id, name, path, size, is_new, uploaded))

    # --- Messages ---
    msgs = [
        (attorney_id, "attorney", "John Smith, Esq.", "We received your documents. Everything looks good — we'll file the formal defense tomorrow. I'll send you a copy once filed.", "2025-03-18 10:42:00"),
        (client_id, "client", "You", "When is my next hearing exactly?", "2025-03-18 14:15:00"),
        (attorney_id, "attorney", "John Smith, Esq.", "April 15th at 9:00 AM, Harris County Court #4. I'll be there on your behalf — you don't need to appear. I'll call you the evening before.", "2025-03-18 14:28:00"),
        (client_id, "client", "You", "Do I need to bring anything to the strategy call on the 13th?", "2025-03-20 09:04:00"),
        (attorney_id, "attorney", "John Smith, Esq.", "Just review the defense strategy doc and jot down questions. Should be 15 minutes max.", "2025-03-20 09:47:00"),
    ]
    for sender_id, sender_type, sender_name, content, created in msgs:
        c.execute("INSERT INTO messages (case_id, sender_id, sender_type, sender_name, content, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                  (case_id, sender_id, sender_type, sender_name, content, created))

    # --- Invoices ---
    invoices = [
        ("5678", "Speeding Defense — Balance Due", 850.0, "due", "May 1, 2025", None),
        ("5670", "Retainer & Initial Filing", 500.0, "paid", "Mar 1, 2025", "2025-03-01"),
        ("5655", "Case Review & Setup Fee", 250.0, "paid", "Feb 1, 2025", "2025-02-01"),
    ]
    for num, desc, amount, status, due, paid in invoices:
        c.execute("INSERT INTO invoices (case_id, invoice_number, description, amount, status, due_date, paid_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (case_id, num, desc, amount, status, due, paid))

    # --- Practice Areas ---
    areas = [
        ("speeding", "Speeding Violations", "🚛", "CDL speeding tickets carry double the consequences. Points, fines, and potential license suspension.", "CDL holders face enhanced penalties for speeding violations. Even a single ticket can trigger CSA points, insurance increases, and employer consequences. Our attorneys specialize in reducing or dismissing speeding citations to protect your commercial driving privileges.", "Fines up to $2,500, CDL suspension for 60+ days, CSA points affecting carrier score, insurance rate increases up to 35%", "Radar calibration challenges, officer training verification, speed survey analysis, reduced charge negotiations"),
        ("logbook-hos", "Logbook / HOS Violations", "📋", "Hours of Service violations threaten your CDL and your carrier's safety rating.", "Federal Hours of Service regulations are complex and heavily enforced. ELD mandate violations, falsified logbook allegations, and HOS infractions can result in out-of-service orders and significant fines. We challenge the evidence and procedural aspects of HOS cases.", "Fines up to $16,000 per violation, out-of-service orders, CSA points, carrier safety rating downgrades", "ELD data analysis, procedural challenges, regulatory interpretation defense, compliance plan negotiation"),
        ("dui-dwi", "DUI / DWI Defense", "🍺", "A DUI charge can end your commercial driving career. We fight to prevent that.", "For CDL holders, the BAC threshold is 0.04% — half the standard limit. A DUI conviction means automatic CDL disqualification for at least one year, and a second offense means lifetime disqualification. The stakes couldn't be higher.", "Mandatory 1-year CDL disqualification (first offense), lifetime disqualification (second), criminal penalties, career termination", "Breathalyzer calibration challenges, field sobriety test procedures, traffic stop legality, blood draw chain of custody"),
        ("reckless-driving", "Reckless Driving", "⚡", "Reckless driving charges carry severe penalties for CDL holders including potential felony classification.", "Reckless driving is one of the most serious traffic offenses for commercial drivers. It can be classified as a major violation leading to CDL disqualification and may even carry felony charges depending on the circumstances.", "CDL disqualification for 60 days (first major), 120 days (second), potential felony charges, heavy fines", "Challenging subjective officer observations, dashcam/witness evidence, speed and conditions analysis, charge reduction"),
        ("overweight-violations", "Overweight Violations", "⚖️", "Overweight and oversize load violations can result in massive fines and out-of-service orders.", "Commercial vehicle weight violations are strictly enforced. Penalties escalate rapidly based on the amount over the legal limit. We challenge scale accuracy, load documentation, and procedural compliance.", "Fines from $500 to $10,000+, out-of-service orders, CSA points, shipper/carrier liability", "Scale calibration records, weight ticket accuracy, load documentation review, shipper liability shifting"),
        ("lane-violations", "Lane Violations", "🛣️", "Improper lane changes and following too closely charges for CDL holders.", "Lane violation charges may seem minor but carry significant consequences for CDL holders. Multiple violations can trigger pattern-based CDL actions and insurance increases.", "Points on CDL, insurance increases, CSA scoring impact, potential CDL review", "Witness testimony challenges, road condition analysis, vehicle dynamics evidence, charge negotiation"),
        ("equipment-violations", "Equipment Violations", "🔧", "DOT equipment violations during inspections can put you out of service immediately.", "Equipment and maintenance violations discovered during DOT inspections can result in immediate out-of-service orders and significant fines. We challenge inspection procedures and help resolve compliance issues.", "Out-of-service orders, fines up to $5,000, CSA points, carrier safety rating impact", "Inspection procedure challenges, pre-existing condition documentation, repair timeline evidence, compliance resolution"),
        ("accident-defense", "Accident Defense", "🛡️", "Commercial vehicle accident charges require immediate, aggressive legal defense.", "Accidents involving commercial vehicles are investigated more thoroughly and penalties are more severe. CDL holders face career-ending consequences from accident-related charges. Immediate legal representation is critical.", "CDL disqualification, criminal charges, massive civil liability, career termination", "Accident reconstruction analysis, witness interviews, electronic data recovery, liability shifting defense"),
    ]
    for slug, name, icon, short, long_desc, penalties, defenses in areas:
        c.execute("""INSERT INTO practice_areas (slug, name, icon, short_description, long_description, penalties, defenses, sort_order)
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                  (slug, name, icon, short, long_desc, penalties, defenses, areas.index((slug, name, icon, short, long_desc, penalties, defenses))))

    # --- Testimonials ---
    testimonials = [
        ("Marcus T.", "OTR Driver, 15 Years", 5, "CDL Advisor saved my career. I was facing a suspension for a speeding ticket in Texas and they got it completely dismissed. Professional, fast, and worth every penny.", "Speeding", "Dismissed", 1),
        ("Robert K.", "Fleet Owner, 22 Trucks", 5, "We use CDL Advisor for all our drivers' legal issues. They understand the industry and the urgency. Response time is incredible — usually within the hour.", "Fleet Defense", "Ongoing Partner", 1),
        ("James W.", "Long-Haul Driver", 5, "Got a DUI charge reduced to a non-moving violation. My attorney knew exactly how to challenge the breathalyzer results. Still driving today because of them.", "DUI/DWI", "Reduced to Non-Moving", 1),
        ("Linda S.", "Company Driver", 5, "After getting a reckless driving charge, I thought my career was over. CDL Advisor fought it and got it reduced to a basic moving violation. Incredible work.", "Reckless Driving", "Reduced Charge", 0),
        ("Tony M.", "Independent Owner-Operator", 5, "Two speeding tickets in different states within a month. CDL Advisor handled both and kept my record clean. The client portal made tracking everything easy.", "Multi-State Speeding", "Both Dismissed", 0),
        ("Sarah P.", "Dispatcher / Fleet Manager", 5, "We've saved thousands in insurance costs by having CDL Advisor handle our drivers' violations. Their success rate speaks for itself.", "Fleet Management", "Cost Savings", 0),
    ]
    for name, title, stars, quote, case_type, result, featured in testimonials:
        c.execute("INSERT INTO testimonials (client_name, client_title, stars, quote, case_type, result, is_featured) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (name, title, stars, quote, case_type, result, featured))

    # --- Results ---
    results_data = [
        ("CDL Speeding — 82 in a 65", "Dismissed — Radar Calibration Challenge", "Texas", "🏆", 1),
        ("DUI / DWI — 0.06 BAC", "Reduced to Non-Moving Violation", "California", "🏆", 2),
        ("Reckless Driving — Highway", "Reduced to Improper Driving", "Virginia", "🏆", 3),
        ("Logbook / HOS Violation", "Dismissed — Procedural Error", "Ohio", "🏆", 4),
        ("Overweight — 8,000 lbs Over", "Fine Reduced 60%", "Georgia", "🏆", 5),
        ("Following Too Closely", "Dismissed — Insufficient Evidence", "Illinois", "🏆", 6),
        ("CDL Speeding — School Zone", "Reduced to Non-Moving", "Florida", "🏆", 7),
        ("Equipment Violation — Brakes", "Resolved — Compliance Plan", "Pennsylvania", "🏆", 8),
        ("Improper Lane Change — CMV", "Dismissed", "New York", "🏆", 9),
    ]
    for case_type, result, location, icon, order in results_data:
        c.execute("INSERT INTO results (case_type, result_text, location, icon, sort_order) VALUES (?, ?, ?, ?, ?)",
                  (case_type, result, location, icon, order))

    # --- Blog Posts ---
    posts = [
        ("what-to-do-after-cdl-ticket", "What to Do Immediately After Getting a CDL Ticket",
         "The first 24 hours after receiving a CDL ticket are critical. Here's your step-by-step action plan to protect your license and livelihood.",
         """<h2>The Critical First 24 Hours</h2>
<p>When you're pulled over and handed a citation, the clock starts ticking. What you do in the first 24 hours can determine whether you keep or lose your CDL. Here's your complete action plan.</p>

<h3>Step 1: Stay Calm and Document Everything</h3>
<p>Pull over safely, be polite to the officer, and once you're back on the road, write down everything you remember — the officer's name, badge number, exact location, weather conditions, traffic flow, and what was said.</p>

<h3>Step 2: Do NOT Pay the Ticket</h3>
<p>This is the most critical advice we can give. Paying a CDL ticket is the same as pleading guilty. Once you pay, the conviction goes on your record and there's very little anyone can do about it. Contact an attorney first.</p>

<h3>Step 3: Contact a CDL Defense Attorney</h3>
<p>Time is your most valuable asset. Many defenses have strict filing deadlines. The sooner you contact an attorney, the more options you have. Most CDL defense attorneys offer free consultations.</p>

<h3>Step 4: Notify Your Employer</h3>
<p>Most fleet employers require notification of any traffic stop or citation within 24-48 hours. Check your company policy. Failure to report can be grounds for termination independent of the ticket outcome.</p>

<h3>Step 5: Gather Evidence</h3>
<p>If possible, return to the location where you were stopped. Take photos of speed limit signs, road conditions, sight lines, and any relevant features. This evidence can be critical for your defense.</p>""",
         "CDL Defense", "Sarah Mitchell", "Senior CDL Attorney", "SM", "📋", 1, "8 min", "2025-03-15"),

        ("cdl-points-system-explained", "The CDL Points System Explained: What Every Driver Must Know",
         "Understanding how points affect your CDL is essential for every commercial driver. Learn the thresholds, consequences, and how to protect yourself.",
         """<h2>How the CDL Points System Works</h2>
<p>The CDL points system is more complex than the standard driver's license system. Commercial drivers face stricter standards, lower thresholds, and more severe consequences.</p>

<h3>Federal vs. State Points</h3>
<p>CDL holders are subject to both federal FMCSA regulations and state-specific point systems. A violation in one state affects your CDL in your home state. There is no escaping consequences by crossing state lines.</p>

<h3>CSA Scores and Their Impact</h3>
<p>The Compliance, Safety, Accountability (CSA) program tracks violations and assigns severity weights. High CSA scores can trigger DOT interventions, carrier audits, and make it difficult to find employment.</p>

<h3>Point Thresholds</h3>
<p>Most states suspend a CDL after accumulating 12-15 points within a specific period. However, the real danger is that even a few points can trigger insurance increases, employer reviews, and CSA score impacts that affect your entire career.</p>""",
         "Regulations", "David Chen", "CDL Defense Attorney", "DC", "📊", 0, "6 min", "2025-03-10"),

        ("speeding-ticket-cdl-guide", "CDL Speeding Tickets: The Complete Defense Guide",
         "Speeding is the most common CDL violation. Learn why it's more serious than you think and how attorneys fight these tickets.",
         """<h2>Why CDL Speeding Tickets Are Different</h2>
<p>For regular drivers, a speeding ticket is an inconvenience. For CDL holders, it can be career-threatening. The enhanced penalties, CSA implications, and employer consequences make every speeding ticket a serious legal matter.</p>

<h3>Enhanced Penalties for CDL Holders</h3>
<p>CDL holders face stricter enforcement of speed limits. In many states, speeding 15+ mph over the limit in a CMV is a serious violation that can lead to CDL disqualification after just two offenses within three years.</p>

<h3>Common Defense Strategies</h3>
<p>Experienced CDL defense attorneys use multiple strategies: challenging radar/lidar calibration, questioning officer training and certification, analyzing speed surveys, negotiating reduced charges, and exploiting procedural errors.</p>""",
         "Speeding", "Sarah Mitchell", "Senior CDL Attorney", "SM", "🚛", 0, "7 min", "2025-03-05"),

        ("dui-cdl-holder-consequences", "DUI as a CDL Holder: Consequences and Defense Strategies",
         "A DUI charge is the most serious threat to your CDL. Understand the consequences and learn how attorneys fight these charges.",
         """<h2>The Career-Ending Threat of DUI</h2>
<p>For CDL holders, a DUI conviction is catastrophic. The legal BAC limit is 0.04% — half the standard 0.08% limit. A first offense means mandatory one-year CDL disqualification. A second offense means lifetime disqualification.</p>

<h3>Defense Strategies That Work</h3>
<p>Despite the severity, DUI charges can be fought effectively. Common defenses include challenging the traffic stop legality, breathalyzer calibration and maintenance records, field sobriety test administration, and blood draw chain of custody.</p>""",
         "DUI/DWI", "Michael Torres", "DUI Defense Specialist", "MT", "🍺", 0, "10 min", "2025-02-28"),

        ("hos-violation-defense", "Hours of Service Violations: Your Rights and Defenses",
         "HOS violations are heavily enforced and carry severe penalties. Learn about your rights during inspections and available defenses.",
         """<h2>Understanding HOS Enforcement</h2>
<p>Hours of Service regulations are enforced through roadside inspections, ELD data review, and carrier audits. Violations can result in immediate out-of-service orders, fines up to $16,000 per violation, and CSA points.</p>

<h3>Common HOS Violations</h3>
<p>The most frequently cited HOS violations include driving beyond the 11-hour limit, exceeding the 14-hour window, failing to take required 30-minute breaks, and falsified or incomplete log entries.</p>

<h3>Defense Approaches</h3>
<p>Effective HOS defense strategies include challenging ELD data accuracy, demonstrating adverse driving conditions exceptions, questioning inspection procedures, and negotiating compliance agreements in lieu of penalties.</p>""",
         "Regulations", "David Chen", "CDL Defense Attorney", "DC", "📋", 0, "6 min", "2025-02-20"),
    ]
    for slug, title, excerpt, content, cat, author, author_title, initials, icon, featured, read_time, published in posts:
        c.execute("""INSERT INTO blog_posts (slug, title, excerpt, content, category, author_name, author_title,
                  author_initials, featured_icon, is_featured, read_time, published_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                  (slug, title, excerpt, content, cat, author, author_title, initials, icon, featured, read_time, published))

    # --- Blog Categories ---
    categories = [
        ("CDL Defense", "cdl-defense", 1),
        ("Regulations", "regulations", 2),
        ("Speeding", "speeding", 1),
        ("DUI/DWI", "dui-dwi", 1),
        ("Industry News", "industry-news", 0),
        ("Driver Tips", "driver-tips", 0),
    ]
    for name, slug, count in categories:
        c.execute("INSERT INTO blog_categories (name, slug, post_count) VALUES (?, ?, ?)", (name, slug, count))

    # --- Locations ---
    locations = [
        ("Houston Main Office", "1200 Main Street, Suite 400", "Houston", "TX", "77002", "(555) 123-4567", "houston@cdladvisor.com", 1, 29.7604, -95.3698, 1),
        ("Dallas Office", "500 Commerce Street, Suite 200", "Dallas", "TX", "75201", "(555) 234-5678", "dallas@cdladvisor.com", 0, 32.7767, -96.7970, 2),
        ("San Antonio Office", "300 Alamo Plaza, Suite 100", "San Antonio", "TX", "78205", "(555) 345-6789", "sanantonio@cdladvisor.com", 0, 29.4241, -98.4936, 3),
        ("Austin Office", "100 Congress Avenue, Suite 300", "Austin", "TX", "78701", "(555) 456-7890", "austin@cdladvisor.com", 0, 30.2672, -97.7431, 4),
        ("Atlanta Office", "200 Peachtree Street NW, Suite 500", "Atlanta", "GA", "30303", "(555) 567-8901", "atlanta@cdladvisor.com", 0, 33.7490, -84.3880, 5),
        ("Chicago Office", "150 N Michigan Avenue, Suite 800", "Chicago", "IL", "60601", "(555) 678-9012", "chicago@cdladvisor.com", 0, 41.8781, -87.6298, 6),
    ]
    for name, addr, city, state, zip_code, phone, email, is_hq, lat, lng, order in locations:
        c.execute("""INSERT INTO locations (name, address, city, state, zip_code, phone, email, is_headquarters, lat, lng, sort_order)
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                  (name, addr, city, state, zip_code, phone, email, is_hq, lat, lng, order))

    # --- Homepage Stats ---
    stats = [
        ("Cases Won", "15,000+", 1),
        ("Success Rate", "95%", 2),
        ("Years Experience", "20+", 3),
        ("States Covered", "50", 4),
    ]
    for label, value, order in stats:
        c.execute("INSERT INTO homepage_stats (label, value, sort_order) VALUES (?, ?, ?)", (label, value, order))

    conn.commit()
    conn.close()
    print("Database seeded successfully.")
