SNAPHUNTERS WEBSITE (1 December 2026)
=====================================

White pages, colours taken from the photographs, one serif and one sans font, motion
done in the stylesheet, and no JavaScript. Every story can be seen two ways:
as a timeline or as a slideshow.


WHERE THIS FOLDER IS
--------------------
The whole project is on GitHub (github.com/Gagan-Sardaar/snaphunters), and Cloudflare Pages
publishes the website from there (see PUBLISHING ON CLOUDFLARE PAGES). This folder on your Mac
is where changes are made and checked before they go up. It sits inside your old site folder
for now; it can be moved anywhere (for example into Documents) and everything keeps working.


WHAT IS IN THIS FOLDER
----------------------
site/           The finished website, which Cloudflare Pages publishes.
                Pages: Home, Portfolio, Films, About, Contact, two pages per couple
                (timeline and slideshow), a watch page per film and the page-not-found
                page with its game. (The two e-book pages are switched off for now: THE E-BOOK.)
content.json    The words that change: each couple's names, type, city, year, story and film link.
galleries.json  How each couple's story is laid out: chapters, photos, layouts, descriptions.
build.py        Rebuilds every page in site/ from content.json and galleries.json (under a second).
images.py       Makes the website's photos in site/img/ (400, 800, 1200 and 2000 px WebP files).
preview.py      Shows site/ on your Mac exactly the way Cloudflare Pages serves it.
src/            Stylesheet, fonts, logo, icons and e-book pictures used by the build.
manifest.json   Written by images.py (every photo's sizes and fingerprint). Do not edit it.
gallery-sheets/ One picture per couple showing every photo with its number (for galleries.json).


LOOK AT IT
----------
On your Mac: double-click "Preview website.command". It opens the site at
http://localhost:8000 and serves it exactly the way Cloudflare Pages will: short addresses
such as /about, old .html addresses sent on to them, and the page-not-found page for any
address that does not exist (try http://localhost:8000/anything). Close the Terminal window
to stop it. (If macOS refuses to open it, right-click it > Open.)

On your phone: every version Cloudflare publishes has its own pages.dev address (see
PUBLISHING ON CLOUDFLARE PAGES), so it can be checked anywhere before it goes on your domain.


OPTIONAL DETAILS
----------------
Every story already reads complete: its type (Wedding, Pre-wedding, Ring ceremony), the
couple's names, a one-line mood written from their photos, and the photos in chapters.
These can be added any time, and each one shows only once it is filled in:
1. City and year for a couple (shown next to the type, for example "Wedding · Chandigarh · 2025").
2. Two to four sentences about the couple (shown under the mood line).
3. Short quotes from couples (see QUOTES FROM COUPLES below).
4. Films for Amrit & Daisy, Karamjeet & Navjot, Aayushi & Nikhil, Jaineet & Manharsh
   and Rahul & Simran (their pages have no "Watch the film" button yet).

To add 1 and 2: open content.json, find the couple, and type between the quotes:
    "city": "Chandigarh",
    "year": "2025",
    "story": "First paragraph.\n\nSecond paragraph."
Then run:   python3 build.py

To see yellow reminders on the pages wherever something is still empty, set
SHOW_REMINDERS = True near the top of build.py and run build.py (set it back before
publishing).


TWO WAYS TO SEE A STORY
-----------------------
Every couple's page has a switch above the photos: Timeline, Slideshow.
  Timeline   <page name>.html            The story's own page: the chapters in the order the
                                         day happened.
  Slideshow  <page name>-slideshow.html  One photo at a time on a dark stage, each over a soft
                                         wash of its own colours. It plays by itself: photos
                                         cross-fade every 5 seconds and slowly draw closer.
                                         While it plays, everything else fades away after a
                                         moment, leaving only the photo and a thin gold line
                                         that times each photo. Tap the photo (phone) or point
                                         at the top of the screen (computer) for Pause, Play and
                                         Stop. Stop, or "Browse", to go through them by hand:
                                         swipe on a phone or iPad; on a computer use the arrows,
                                         the arrow keys or the trackpad.
The Timeline/Slideshow switch opens the slideshow already playing. Tapping a photo in the
timeline opens it in the slideshow without playing, so it stays on screen; in Safari and
Chrome the photo grows from where it was into the full screen. To change the timing, edit
SLIDE, FADE and LEAD near "Autoplay" in build.py (seconds per photo, cross-fade, loading
ahead). Both show the same photos in the same order, straight from galleries.json, so there
is nothing extra to edit.
Search engines are pointed to the timeline page; the slideshow is a view of it.


GALLERIES: galleries.json
-------------------------
Every couple's story is laid out from galleries.json, written after looking at all
480 photos of the old site: a one-line mood under the names, then chapters in the
order the day happened (Getting ready, Haldi, The Anand Karaj, The two of them ...).
Each chapter is a list of blocks:
    wide    one landscape photo across the whole screen
    full    one landscape photo at page width
    single  one photo, centred and narrower
    row     two or three photos side by side, drawn at the same height
Each photo has an "alt": a short description for screen readers and image search.
"cover" is the photo on the couple's card on the Portfolio page.

Photos are named by their number in the couple's folder of the old site, with the
files sorted by name. gallery-sheets/<page name>.jpg shows every photo with its number;
the ones already in the gallery have a green frame. Some old pages were album pages
with several photos on one card: "9.2" is the second photo cut out of card 9, and its
"box" in the "photos" list says where it is cut from.

To change a gallery: edit galleries.json (move, add or remove photos, or change a
block's "kind"), then run   python3 images.py   and then   python3 build.py
images.py only resizes photos that are new or changed, so this takes seconds.


CHANGE A COUPLE'S PHOTOS
------------------------
To replace a couple's gallery with your own photos instead:
  1. Make a folder photos/<page name>/, for example photos/Wedding-Jatin-Shailja/
  2. Copy in 20-30 photos, named in the order they should appear (01.jpg, 02.jpg ...).
     Landscapes show full width, upright photos side by side in pairs,
     and the first upright photo becomes the cover on the Portfolio page.
  3. Run:   python3 images.py   and then   python3 build.py
A photos folder overrides galleries.json for that couple (simple automatic layout).


ADD A NEW WEDDING
-----------------
Copy one couple's block in content.json and change:
  "slug"   the page address, for example "Wedding-Aman-Riya"
  "type"   "Wedding", "Pre-wedding" or "Ring ceremony"
  "names", "city", "year", "story", "film", and "order" (0 shows first on the homepage)
Then give it photos: a photos/<page name>/ folder (see above) or a galleries.json entry.
Run images.py and build.py. Its timeline and slideshow pages are made together.


FILMS
-----
The Films page opens with the newest film's moving preview, then shows all the films in two
columns, newest first, with a quiet filter (All films, Weddings, Pre-weddings, Ring
ceremonies). Each film has its own page (<page name>-film.html): the film on a dark screen,
its details, a link to the couple's photographs and more films. The YouTube player only
loads when someone presses play, so the pages stay fast and nothing is sent to YouTube
before that.

"Watch the film" is always the same round play button with the film's length beside it,
and a soft glow spreading from it every few seconds, so anyone can see at a glance that it
plays a film. It sits under the couple's names, on the slideshow's last card ("Watch their
film") and on the homepage ("Watch the films").

The moving preview: the couple's photos dissolve into one another, each slowly moving closer,
in a loop. It opens the Films page, and closes each couple's page that has a film ("Their
story, in motion"). Computers and tablets show landscape photos only, filling the frame edge
to edge: on a computer they fill the right two-thirds and fade into the dark on the left,
where the words sit, so the couple is never behind the words; on a tablet the photo sits on
top with the words below. Phones show four upright photos with the words below. Each photo
loads three seconds before its turn, so the preview never slows a page down. Visitors whose
phone asks for less motion see the first photo only.

Every film's photos were chosen by hand in FILM_TEASERS in build.py, separately for computers
(landscape) and phones (upright): the couple together where possible, moments across the
day, and no crowds of guests. Couples with fewer than four strong landscape photos play two
or three on computers (Vishakha & Mandeep and Sid & Jassu two; Harman & Jagwinder, Maninder &
Gurinder, Harman & Minakshi and Garima & Vicky three) rather than show a weaker one. To
change them, edit the lists; the first photo opens the preview. For example
    'Wedding-Arshdeep-Tania': {'computer': ['31 50 22', '8 50 30', '18 50 40', '34 50 45'],
                               'phone': ['28', '6', '20', '36']},
Each photo is its number on gallery-sheets/<page name>.jpg. The two optional numbers after it
say where to anchor the crop, across and down in percent: '31 50 22' keeps more of the top of
photo 31 (0 0 is the top-left corner, 100 100 the bottom-right). Without them phones keep
the upper part of a photo, where faces usually are, and computers the middle. An upright
photo in a 'computer' list is skipped (build.py says so). A couple left out of FILM_TEASERS
gets photos picked evenly through the day.
Then run   python3 build.py

To add a film: put its YouTube link in the couple's "film" in content.json. Optionally add
    "film_length": 232,                         (seconds; shown as 3:52 on the picture)
    "film_date": "2025-06-16T05:30:51-07:00",   (when it went up on YouTube)
and "film_kind": "Wedding" when the film is a different kind from the photo story (as for
Harman & Minakshi, whose photo story is a pre-wedding and whose film is the wedding).
Then run   python3 build.py


PAGE NOT FOUND
--------------
Anyone who follows an old or mistyped link lands on "This page is out of focus": the way back
to the Portfolio and the homepage, and a small game, Catch the moment. The lens hunts for focus
over a real photograph and the visitor taps the instant it turns sharp, when the focus point
glows gold. Three moments (Seerat & Manik's ring, Jatin & Shailja's entrance and Vishakha &
Jagdeep's trick shot), each a little faster than the last, then a contact sheet with the score
and links to the three stories. Like the rest of the site it runs without JavaScript; visitors
whose device asks for less motion see the page without the game. To use other photos or change
the pace, edit GAME and GAME_SPEED in build.py and run it.


QUOTES FROM COUPLES
-------------------
Short quotes show on the homepage, on About and on each couple's own page.
Open content.json and add a "quotes" list after the stories list, like this
(note the comma after the ] that closes the stories):

    ],
    "quotes": [
      {"text": "Their words, one or two sentences.", "names": "Jatin & Shailja",
       "slug": "Wedding-Jatin-Shailja"}
    ],
    "ebook": ...

"slug" is the couple's page name; leave it out for a quote with no story page.


PHOTOS OUTSIDE THE STORIES
--------------------------
The big photos on the homepage, About, Contact and Films are chosen at the top of
build.py: HERO, FILMS_BAND, STUDIO_PHOTO, ENQUIRY_BAND, CONTACT_PHOTO and FILM_PHOTOS.
Each is a page name and a photo number from galleries.json (the number on
gallery-sheets/<page name>.jpg), plus a short description of what it shows.
Change one, then run   python3 build.py

HERO_FOCUS is where the camera's focus point locks in the homepage opening, as a
share of the photo's width and height from 0 to 1. It is set to the bride's face
(0.60 across, 0.50 down). Update it whenever you change HERO.


THE E-BOOK
----------
The e-book for photographers (an English and a Hindi page, each with its Razorpay payment link)
is switched off for now: SHOW_EBOOK = False near the top of build.py. While it is off its pages
are not built, the footer does not link to it, the sitemap leaves it out, and its old addresses
(/e-book-english and /e-book-hindi) send visitors to the homepage. Its words, pictures and
payment links stay in content.json and src/, so nothing is lost.
To bring it back: set SHOW_EBOOK = True, run python3 build.py, then commit and push.
To switch it off again later: set False, run build.py, and delete site/e-book-english.html,
site/e-book-hindi.html, site/share/ebook-en.jpg and site/share/ebook-hi.jpg (build.py names
the two pages it no longer makes, but never deletes anything itself).


THE NAME AT THE TOP
-------------------
WORDMARK = True sets "Snap Hunters" in type at the top of every page.
WORDMARK = False shows the old logo picture (src/icons/logo.svg) instead.


COLOURS AND TYPE
----------------
The colours were measured from the photographs: most of their colour is warm skin
and gold tones (about 60%) and wedding reds (about 30%). The pages stay white so the
photos carry the colour; the warm ivory, the ink and an antique gold (#87663a, from the
jewellery and zari) echo them. Every text colour passes the WCAG AA contrast check.
Headings use Cormorant Garamond Light (romantic and editorial), everything else Jost
(clean and modern). Sizes grow smoothly from phone to large screen.
All of it is at the top of src/site.css (":root").


MOTION
------
All of it is in src/site.css (the "Motion" part at the end), with no JavaScript.
  Opening    On the homepage the photo appears as if seen through the camera: the
             focus point finds the bride, the picture pulls sharp, a soft flash fires
             and the viewfinder lifts away (about two seconds).
  Scrolling  Words and photos ease up as they come into view, photos settle into their
             frames, photos in a row arrive one after another, wide photos drift a
             little slower than the page, and a thin gold line at the top shows how far
             through a story you are.
  Slideshow  The photo in the middle is full size; the ones leaving shrink and fade, and the
             colour wash behind them dissolves from one photo's colours into the next.
             Playing, photos cross-fade and slowly draw closer.
  Films      The play button breathes with a soft glow, the film preview dissolves from
             photo to photo, and the chosen film's photo grows into the player.
  Pages      Pages cross-fade, and a tapped photo grows into the slideshow.
Only movement and fading are animated, which iPhones, iPads and computers draw on the
graphics chip, so scrolling stays smooth. Browsers that cannot do scroll-linked motion
show everything in place. Motion switches off for anyone who has asked their phone or
computer for reduced motion. The photo at the top of a page never waits for it.


SPEED
-----
- Each page carries only the styles it uses, inside the page, so the first screen
  draws without waiting for another file.
- Every photo file is named after a fingerprint of the photo, for example
  img/Wedding-Arshdeep-Tania/34.6e5bb9b4-800.webp. A changed photo gets a new name,
  so browsers keep photos for a year (site/_headers) and still see every change.
- Phones get the smallest photo that looks sharp on their screen, and photos further
  down a page load only as you get near them. In the slideshow the next photo
  loads while you look at the current one, and while it plays each photo loads a few
  seconds before its turn. The colour washes are tiny blurred copies (about 1 KB each,
  made by images.py) that the browser stretches, so they cost almost nothing.
- Chrome and Edge start opening the page you are about to visit when you point at or
  near a link (speculation rules: plain data in each page, like the business details
  for search engines).


BEFORE THE SITE GOES LIVE: SET ITS ADDRESS
------------------------------------------
Open build.py and fill in SITE_URL near the top with the site's public address,
for example   SITE_URL = 'https://snaphunters.in'   (no slash at the end).
Then run   python3 build.py   again. That adds what search engines and AI search
read: a canonical link on every page, site/sitemap.xml, the sitemap line in
site/robots.txt, English/Hindi links between the two e-book pages (when it is on), breadcrumbs,
and a 1200 x 630 preview picture per page (site/share/) for WhatsApp, Instagram
and Facebook link previews.
After the site is live, add it to Google Search Console and Bing Webmaster Tools
and submit the sitemap address (your address + /sitemap.xml).


BUSINESS DETAILS
----------------
Phone, WhatsApp, email, Calendly and social links are at the top of build.py.
WhatsApp currently uses +91 98887 77552 (the same as the phone number). The studio's name is
there too (BRAND = 'Snap Hunters'; the old spelling 'Snaphunters' is kept for Google so searches
for it still find the site), and where it is (REGION = 'Punjab').

"Check availability" is the main action everywhere: at the top right of every page on a
computer, in a small button in the corner on phones and tablets (it appears once the first
screen has scrolled away), on the homepage and in the "Tell us about your wedding" band. It
opens WhatsApp with a message already written ("Hi Snap Hunters, I'd like to check your
availability. Date: City: Events:"), so a couple only fills in their details and presses send.
The Contact page has no separate button: its list (WhatsApp, Phone, Email, Video call,
Instagram) is the way in, and its WhatsApp line opens the same message. Change the message at
AVAILABILITY near the top of build.py; set FLOATING_BUTTON = False to remove the corner button.
"Or check availability on a video call" (under the button, in the footer, and the Video call
line on Contact) opens the 30-minute Calendly call.


EASY FOR EVERYONE
-----------------
The site is written for couples and families who are not used to websites:
- The menu says Portfolio, Films, About and Contact.
- The homepage offers two first steps (See our work, Check availability) and four pictures
  to choose from: Weddings, Pre-weddings, Ring ceremonies and Films.
- Short lines say what to do: "Choose a couple to see their day", "Scroll down for all the
  photos, or tap any photo to see it larger", "Swipe, or use the arrows", "Tap the photo to
  pause", "Choose one to watch it here". On a computer they say "click" instead of "tap".
- Everything can be reached with a finger (44-pixel targets), with the keyboard, and with a
  screen reader; text is large enough to read and passes contrast checks.


PUBLISHING ON CLOUDFLARE PAGES
------------------------------
GitHub holds the whole project; Cloudflare Pages copies the finished site/ folder from it and
puts it online. Nothing is built on Cloudflare, so what you check with "Preview website.command"
is exactly what goes live.

Your current site was uploaded to Cloudflare by hand, and a project made that way cannot be
connected to GitHub later, so the new site goes into a new Pages project:
1. Cloudflare dashboard > Workers & Pages > Create > Pages > connect to Git (GitHub). Let
   Cloudflare see the snaphunters repository and choose it.
2. Settings: Production branch: main. Framework preset: None. Build command: leave it empty.
   Build output directory: site. Then Save and Deploy.
3. A minute or two later the site is at <project name>.pages.dev. Check it on your phone and
   computer. (pages.dev addresses are kept out of Google on purpose, in site/_headers, so only
   your domain is ever listed.)
4. When you are happy, move your domain. In the OLD project: Custom domains > the three dots
   beside snaphunters.in > Remove domain (and the same for www.snaphunters.in if it is there).
   In the NEW project: Custom domains > Set up a custom domain > snaphunters.in. Cloudflare
   sets up the DNS record and HTTPS itself; allow a few minutes for the switch.
5. Send www to the main address, so anyone who types www.snaphunters.in lands on
   https://snaphunters.in (one address keeps Google's ranking in one place):
   a. Cloudflare dashboard > Bulk Redirects > create a list with one entry:
      Source URL: www.snaphunters.in   Target URL: https://snaphunters.in   Status: 301,
      with Preserve query string, Subpath matching, Preserve path suffix and Include
      subdomains all ticked.
   b. Create a bulk redirect rule that uses the list.
   c. DNS: there must be a record named www set to Proxied (orange cloud). If there is none,
      add one: Type A, Name www, IPv4 address 192.0.2.1, Proxied. The address is only a
      placeholder, because the redirect answers first.
   Then try www.snaphunters.in/about: it should open https://snaphunters.in/about.
6. The site's address is already set (SITE_URL near the top of build.py is
   https://snaphunters.in), so every page has its canonical link, link-preview picture for
   WhatsApp, Instagram and Facebook, and the sitemap for Google. In Google Search Console, add
   snaphunters.in and submit https://snaphunters.in/sitemap.xml.

After that, every change is: edit, run python3 build.py, check with the preview, then commit
and push to GitHub (GitHub Desktop is the easiest way, or ask Claude). Cloudflare publishes each
push by itself in about a minute, and any earlier version can be put back from the project's
Deployments list.

The site has no JavaScript; keep it that way on Cloudflare: leave Rocket Loader off, and turn
on Web Analytics only if you are happy for it to add its small script (the analytics in the
Cloudflare dashboard itself need nothing on the pages). Email addresses on the pages are marked
so that Cloudflare's Email Address Obfuscation, which is on by default, leaves them alone.


REQUIREMENTS
------------
Python 3 (for the preview and build.py) and Pillow (for images.py, and for build.py's
link-preview pictures and the homepage's soft opening photo):
    python3 -m pip install --user pillow
images.py finds the old site by itself when this folder sits beside it or inside it.
If it is somewhere else:
    python3 images.py "/path/to/Snaphunters - HTML"
If images.py is stopped part way, run it again: it carries on where it left off.


ADDRESSES AND REDIRECTS
-----------------------
Pages link to each other by their short addresses (/about, /Wedding-Arshdeep-Tania), the form
Cloudflare Pages serves, so no click waits for a redirect; old .html addresses from Google or
Instagram are sent on to the short ones. The 17 story pages keep their old names; their
slideshow pages sit beside them. site/_redirects sends the three old collection pages to the
Portfolio page. site/_headers sets caching, HTTPS and basic security headers, and keeps the
pages.dev addresses out of search results. site/404.html is shown for unknown addresses.
site/robots.txt lets every search engine and AI search crawler in (Google, Bing, ChatGPT
search, Perplexity, Claude).
