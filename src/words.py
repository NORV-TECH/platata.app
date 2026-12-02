# Every word on the website, in English and Spanish (WEBSITE-A-1, Monti 2 Dec 2026: "Yes, I like this. Let's go with this" — design A;
# "you got to keep languages, Spanish, English"). Each text is [English, Spanish]. The menus, services, kinds and items come from the
# app's own catalog (src/data/site.json, made by src/make_data.py); these are the website's own words.
# Rules: never "free" / "gratis" (WORDS-1); a screen named here must exist in img/site/s/ (make_data.py copies exactly these).

LANGS = ["en", "es"]

U = {
    "download": ["Download the app", "Descarga la app"], "apply": ["Apply now", "Solicita ahora"],
    "bandUs": ["Take cards today.", "Acepta tarjetas hoy."],
    "bandUs2": ["Download the app, apply for card processing, get approved today.", "Descarga la app, solicita el procesamiento de tarjetas y te aprueban hoy."],
    "bandP": ["Get approved right now.", "Te aprobamos ahora mismo."],
    "bandP2a": ["Apply with", "Solicita con"], "bandP2b": [", install Platata, take cards today.", ", instala Platata y acepta tarjetas hoy."],
    "rateFor": ["Card rate · {k}:", "Tarifa con tarjeta · {k}:"],
    "st1": ["Download", "Descarga"], "st2": ["Apply for card processing", "Solicita el procesamiento"], "st3": ["Get approved today", "Te aprueban hoy"],
    "android": ["On Android today. iPhone soon.", "En Android hoy. iPhone pronto."],
    "ap1": ["Your business", "Tu negocio"], "ap2": ["About you", "Sobre ti"], "ap3": ["Your card sales", "Tus ventas con tarjeta"],
    "fBiz": ["Business name", "Nombre del negocio"], "fPhone": ["Business phone", "Teléfono del negocio"], "fName": ["Your name", "Tu nombre"], "fEmail": ["Email", "Correo"],
    "fSales": [["Card sales a month", "Under $10,000", "$10,000 to $50,000", "Over $50,000"], ["Ventas con tarjeta al mes", "Menos de $10,000", "$10,000 a $50,000", "Más de $50,000"]],
    "next": ["Next", "Siguiente"], "send": ["Apply", "Solicitar"],
    "apWith": ["Apply with", "Solicita con"], "apNow": [". Get approved right now.", ". Te aprobamos ahora mismo."],
    "apOpen": ["Applications open when", "Las solicitudes abren cuando"], "apOpen2": ["goes live.", "esté en línea."],
    "allFeats": ["See all {n} features", "Ver las {n} funciones"], "compare": ["How we compare", "Cómo nos comparamos"],
    "switch": ["Switching from Toast or Square?", "¿Te cambias de Toast o Square?"],
    "home": ["Home", "Inicio"], "seeType": ["See Platata for {x}", "Ver Platata para {x}"], "more": ["+{n} more", "+{n} más"],
    "nav": {"restaurants": ["Restaurants", "Restaurantes"], "services": ["Services", "Servicios"], "grocery": ["Grocery", "Tiendas"],
            "trucks": ["Food trucks", "Food trucks"], "hardware": ["Hardware", "Equipos"], "themes": ["Themes", "Temas"], "partners": ["Partners", "Socios"]},
    "menuTab": ["Your menu", "Tu menú"], "svcTab": ["Your services", "Tus servicios"], "shelfTab": ["Your shelves", "Tus estantes"], "stylesTab": ["Your style", "Tu estilo"],
    "tradesTab": ["What you do", "Lo que haces"], "min": ["min", "min"], "langName": ["English", "Español"], "light": ["Light or dark", "Claro u oscuro"],
    "privacy": ["Privacy", "Privacidad"], "features": ["Features", "Funciones"], "mainNav": ["Main", "Principal"], "crumbs": ["Breadcrumb", "Ruta"],
    "kinds": ["Kinds of business", "Tipos de negocio"], "tagline": ["The register on your counter. The business in your pocket.", "La caja en tu mostrador. El negocio en tu bolsillo."],
    "eyebrowHome": ["Point of sale for restaurants, services and stores", "Punto de venta para restaurantes, servicios y tiendas"],
}
# INDUSTRY-RATES-1: the plan lines of the partner portal's rate sheet, in the page's language (brand.js keeps the same words)
RATE_WORDS = {"In person": ["in person", "en persona"], "Sales under $15": ["for sales under $15", "en ventas de menos de $15"],
              "Invoices and keyed": ["for invoices and keyed", "en facturas y tecleadas"], "Recurring and online": ["for recurring and online", "en pagos recurrentes y en línea"],
              "Cards": ["for cards", "con tarjeta"], "Bank payments": ["for bank payments", "en pagos por banco"]}


def J(tab, h, p, items):
    return {"tab": tab, "h": h, "p": p, "items": items}


# a part: [name, line, tablet screen or None, phone screen, second phone or None]
MONEY_P = ["Every transfer to your bank, funding when you need it, and your day in numbers.", "Cada transferencia a tu banco, financiamiento cuando lo necesites y tu día en números."]
TEAM_H = ["Your team, handled.", "Tu equipo, en orden."]
SHIFTS = [["Shifts", "Turnos"], ["Plan the week and publish it.", "Planea la semana y publícala."], None, "kcal-all-10"]
PAYROLL = [["Payroll", "Nómina"], ["Pay day from the hours, taxes worked out.", "El día de pago sale de las horas, con los impuestos calculados."], None, "pay-stub-0"]
FUNDING = [["Funding", "Financiamiento"], ["Offers based on your card sales.", "Ofertas según tus ventas con tarjeta."], None, "mn-fu-funders"]
TRANSFERS = lambda k: [["Transfers", "Transferencias"], ["What's in each one, to the cent.", "Qué trae cada una, al centavo."], None, k]
ONPHONE = lambda k: [["On your phone", "En tu teléfono"], ["Today's sales, the next transfer, then your funding.", "Las ventas de hoy, la próxima transferencia y tu financiamiento."], None, k]
MONEY = lambda ws, tr, third=FUNDING: J(["Your money", "Tu dinero"], ["Know where your money is.", "Sabe dónde está tu dinero."], MONEY_P, [ONPHONE(ws), TRANSFERS(tr), third])
CARDS_TODAY = ["Take cards today.", "Acepta tarjetas hoy."]
GETPAID = ["Get paid", "Cobra"]

TYPES = {
    "restaurants": {
        "slug": "restaurants", "nav": "restaurants", "feats": 42, "industry": "restaurant", "old": "restaurants",
        "plural": ["restaurants", "restaurantes"], "h1": ["Restaurant POS", "Punto de venta para restaurantes"],
        "title": ["Restaurant POS · Take cards today · Platata", "Sistema POS para restaurantes · Acepta tarjetas hoy · Platata"],
        "say": ["Take orders at the counter or the table, send them to the kitchen, and take cards today.", "Toma pedidos en el mostrador o en la mesa, mándalos a la cocina y acepta tarjetas hoy."],
        "short": ["Take orders, send them to the kitchen, take cards today.", "Toma pedidos, mándalos a la cocina, acepta tarjetas hoy."],
        "kindSay": ["Your menu comes ready for your kind of restaurant. Take orders, send them to the kitchen, and take cards today.",
                    "Tu menú viene listo para tu tipo de restaurante. Toma pedidos, mándalos a la cocina y acepta tarjetas hoy."],
        "home": [[["The register", "La caja"], ["Every dish one tap away, on the counter and on your waiters' phones.", "Cada plato a un toque, en el mostrador y en el teléfono de tus meseros."], "r-tablet-0", "frame-workspace-0"],
                 [["Your money, on your phone", "Tu dinero, en tu teléfono"], ["Today's sales, every transfer to your bank, and funding.", "Las ventas de hoy, cada transferencia a tu banco y financiamiento."], None, "mn-tr-one-maple"],
                 [["Take cards today", "Acepta tarjetas hoy"], ["Customers tap their card on your phone. No card reader to buy.", "Tus clientes acercan su tarjeta a tu teléfono. Sin lector que comprar."], None, "conn-card-0"]],
        "stage": ["r-tablet-0", "r-dish-choices-0"],
        "jobs": [
            J(["Take orders", "Toma pedidos"], ["Take the order anywhere.", "Toma el pedido donde sea."], ["At the counter, or at the table from your waiters' own phones.", "En el mostrador, o en la mesa desde el teléfono de cada mesero."],
              [[["Every dish, one tap", "Cada plato, un toque"], ["Sizes, sides and combos ask for themselves.", "Tamaños, acompañantes y combos se preguntan solos."], "r-tablet-0", "r-emp-register-0"],
               [["Tables", "Mesas"], ["Pick the table. Its bill stays open until it pays.", "Elige la mesa. Su cuenta queda abierta hasta que paga."], None, "r-which-table-0"],
               [["Sold out, everywhere", "Agotado, en todas partes"], ["One tap takes it off every register and online.", "Un toque lo quita de cada caja y de tu tienda en línea."], None, "r-sold-out-0"]]),
            J(["Kitchen", "Cocina"], ["Orders fly to the kitchen.", "Los pedidos vuelan a la cocina."], ["The kitchen screen shows each order the moment it's sent.", "La pantalla de cocina muestra cada pedido en cuanto se envía."],
              [[["The kitchen screen", "La pantalla de cocina"], ["Cooks tap a dish when it's ready.", "El cocinero toca el plato cuando está listo."], "r-kds-0", "r-current-sale-0"],
               [["Add a screen", "Agrega una pantalla"], ["Any tablet in the kitchen. Type its code and it's on.", "Cualquier tableta en la cocina. Escribe su código y listo."], None, "r-kds-add-0"],
               [["Drinks go to the bar", "Las bebidas van a la barra"], ["Waiters sell drinks from their own phones.", "Los meseros venden bebidas desde su teléfono."], "bar-tablet", "bar-staff"]]),
            J(GETPAID, CARDS_TODAY, ["Customers tap their card on your phone. No card reader to buy.", "Tus clientes acercan su tarjeta a tu teléfono. Sin lector que comprar."],
              [[["Tap to Pay on your phone", "Cobra con tu teléfono"], ["Get approved today, take cards today.", "Te aprueban hoy, cobras hoy."], None, "conn-card-0"],
               [["Split the bill", "Divide la cuenta"], ["By seat, by dish, evenly or by amount.", "Por asiento, por plato, en partes iguales o por monto."], None, "r-split-0"],
               [["The customer sees the total", "El cliente ve el total"], ["A screen that faces the customer.", "Una pantalla que mira al cliente."], "r-display-0", "r-charge-0"]]),
            J(["Your team", "Tu equipo"], TEAM_H, ["Shifts, the time clock and payroll, on everyone's own phone.", "Turnos, reloj de entrada y nómina, en el teléfono de cada uno."],
              [SHIFTS, [["Time clock", "Reloj de entrada"], ["They clock in on their own phone.", "Marcan entrada en su propio teléfono."], None, "time-clock-0"], PAYROLL]),
            J(["Online orders", "Pedidos en línea"], ["Orders come in from everywhere.", "Los pedidos llegan de todas partes."], ["Your own online store, ordering from the table, and delivery apps.", "Tu propia tienda en línea, pedidos desde la mesa y apps de entrega."],
              [[["Your online store", "Tu tienda en línea"], ["Your menu with photos, at your own link.", "Tu menú con fotos, en tu propio enlace."], None, "store-menu"],
               [["Order from the table", "Piden desde la mesa"], ["They scan, order and pay from their phone.", "Escanean, piden y pagan desde su teléfono."], "r-selforder-tablet-0", "r-selforder-web-0"],
               [["Delivery apps", "Apps de entrega"], ["Uber Eats orders land on your register.", "Los pedidos de Uber Eats llegan a tu caja."], None, "r-delivery-inbox-0"]]),
            MONEY("frame-workspace-0", "mn-tr-one-maple"),
        ]},
    "services": {
        "slug": "services", "nav": "services", "feats": 33, "industry": "peluqueria", "old": "services",
        "plural": ["services", "servicios"], "h1": ["POS and booking for services", "Punto de venta y citas para servicios"],
        "title": ["POS and booking for services · Take cards today · Platata", "Sistema POS y citas para servicios · Acepta tarjetas hoy · Platata"],
        "say": ["Bookings, clients and your team in one app, and take cards today.", "Citas, clientes y tu equipo en una app, y acepta tarjetas hoy."],
        "short": ["Bookings, clients and your team, and take cards today.", "Citas, clientes y tu equipo, y acepta tarjetas hoy."],
        "kindSay": ["Pick what you do and your services come ready, with their minutes and prices. Book, charge and pay your team.",
                    "Elige lo que haces y tus servicios vienen listos, con sus minutos y precios. Agenda, cobra y paga a tu equipo."],
        "home": [[["The register", "La caja"], ["Every service with its minutes and price, one tap away.", "Cada servicio con sus minutos y su precio, a un toque."], "s-tablet-0", "s-workspace-0"],
                 [["Your money, on your phone", "Tu dinero, en tu teléfono"], ["Today's sales, every transfer to your bank, and funding.", "Las ventas de hoy, cada transferencia a tu banco y financiamiento."], None, "mn-tr-one-salon"],
                 [["Take cards today", "Acepta tarjetas hoy"], ["Clients tap their card on your phone. No card machine to buy.", "Tus clientes acercan su tarjeta a tu teléfono. Sin terminal que comprar."], None, "conn-card-0"]],
        "stage": ["s-tablet-0", "s-services-0"],
        "jobs": [
            J(["Bookings", "Citas"], ["Book a client in a few taps.", "Agenda a un cliente en pocos toques."], ["What, for whom, who does it and when. Reminders go out by text.", "Qué, para quién, quién lo hace y cuándo. Los recordatorios salen por texto."],
              [[["New booking", "Nueva cita"], ["Taken times are crossed out.", "Las horas ocupadas aparecen tachadas."], None, "s-new-booking-0"],
               [["Your day", "Tu día"], ["Every booking, by person.", "Cada cita, por persona."], None, "s-day-0"],
               [["Text reminders", "Recordatorios por texto"], ["When they book, when it moves, and the day before.", "Cuando reservan, cuando cambia y antes de la cita."], None, "s-texts-0"]]),
            J(["Book online", "Reservas en línea"], ["Clients book themselves.", "Tus clientes reservan solos."], ["Your own booking page. A deposit stops no-shows.", "Tu propia página de reservas. Un depósito frena a los que no llegan."],
              [[["Your booking page", "Tu página de reservas"], ["Your hours and the services you choose.", "Tus horarios y los servicios que elijas."], None, "s-booking-page-0"],
               [["A deposit to book", "Un depósito para reservar"], ["Ask for nothing, a card or a deposit.", "Pide nada, una tarjeta o un depósito."], None, "s-noshow-0"],
               [["Charge a no-show", "Cobra al que no llegó"], ["Keep the deposit, or charge the card on file.", "Quédate con el depósito o cobra la tarjeta guardada."], None, "s-noshow-fee-0"]]),
            J(GETPAID, CARDS_TODAY, ["On the counter tablet or your phone. Tips go to whoever did the work.", "En la tableta del mostrador o en tu teléfono. La propina va a quien hizo el trabajo."],
              [[["Every service, one tap", "Cada servicio, un toque"], ["Your services with their minutes and prices.", "Tus servicios con sus minutos y precios."], "s-tablet-0", "s-register-0"],
               [["Tap to Pay on your phone", "Cobra con tu teléfono"], ["No card machine to buy.", "Sin terminal que comprar."], None, "conn-card-0"],
               [["Tips", "Propinas"], ["The client picks it. It goes to who did the work.", "El cliente la elige. Va a quien hizo el trabajo."], None, "s-tip-0"]]),
            J(["Clients", "Clientes"], ["Know every client.", "Conoce a cada cliente."], ["Their visits, what they spent, their photos and notes.", "Sus visitas, lo que gastaron, sus fotos y notas."],
              [[["Your clients", "Tus clientes"], ["When they come next, and what they spent.", "Cuándo vuelven y cuánto gastaron."], None, "s-clients-0"],
               [["Photos and notes", "Fotos y notas"], ["Before and after, on every visit.", "El antes y el después, en cada visita."], None, "s-notes-0"],
               [["Packs and memberships", "Paquetes y membresías"], ["Get paid ahead, every month by itself.", "Cobra por adelantado, cada mes solo."], None, "s-plans-1"]]),
            J(["Your team", "Tu equipo"], TEAM_H, ["Shifts, commissions and payroll, on everyone's own phone.", "Turnos, comisiones y nómina, en el teléfono de cada uno."],
              [SHIFTS, [["Commissions", "Comisiones"], ["Added up after every sale.", "Se suman después de cada venta."], None, "s-commissions-1"], PAYROLL]),
            MONEY("s-workspace-0", "mn-tr-one-salon"),
        ]},
    "grocery": {
        "slug": "grocery", "nav": "grocery", "feats": 31, "industry": "grocery", "old": "grocery",
        "plural": ["stores", "tiendas"], "h1": ["Grocery and corner store POS", "Punto de venta para tiendas y bodegas"],
        "title": ["Grocery and corner store POS · Take cards today · Platata", "Sistema POS para tiendas y bodegas · Acepta tarjetas hoy · Platata"],
        "say": ["Scan, weigh and sell, know what's on the shelf, and take cards today.", "Escanea, pesa y vende, sabe qué hay en el estante y acepta tarjetas hoy."],
        "short": ["Scan, weigh and sell, and take cards today.", "Escanea, pesa y vende, y acepta tarjetas hoy."],
        "kindSay": ["Scan it and its name is already there. Loose items come ready too. Take cards, EBT SNAP and tabs.",
                    "Escanéalo y su nombre ya está. Los productos sueltos también vienen listos. Acepta tarjeta, EBT SNAP y fiado."],
        "home": [[["The register", "La caja"], ["Scan, tap or type. The sale shows beside your items.", "Escanea, toca o escribe. La venta aparece junto a tus productos."], "g-tab-sale-0", "g-ws-home-0"],
                 [["Your money, on your phone", "Tu dinero, en tu teléfono"], ["Today's sales, every transfer to your bank, and funding.", "Las ventas de hoy, cada transferencia a tu banco y financiamiento."], None, "mn-tr-one-corner"],
                 [["Take cards today", "Acepta tarjetas hoy"], ["Cards, cash, EBT SNAP and tabs.", "Tarjeta, efectivo, EBT SNAP y fiado."], None, "conn-card-0"]],
        "stage": ["g-tab-scan-0", "g-nobarcode-0"],
        "jobs": [
            J(["Scan and sell", "Escanea y vende"], ["Scan it, sell it.", "Escanéalo, véndelo."], ["Point the camera or a scanner at the barcode. 941,528 products already have their names.", "Apunta la cámara o un escáner al código. 941,528 productos ya tienen su nombre."],
              [[["Every item, one tap", "Cada producto, un toque"], ["Your items with prices, the sale beside them.", "Tus productos con precios y la venta al lado."], "g-tab-sale-0", "g-register-0"],
               [["Scan", "Escanea"], ["The camera or a scanner reads the barcode.", "La cámara o un escáner lee el código."], "g-tab-scan-0", "g-scan-0"],
               [["Sold by weight", "Por peso"], ["Type the weight. The price works itself out.", "Escribe el peso. El precio sale solo."], None, "g-weight-0"]]),
            J(["Items and stock", "Productos e inventario"], ["Know what's on the shelf.", "Sabe qué hay en el estante."], ["Count once. Every sale takes one off, and the app tells you what runs low.", "Cuenta una vez. Cada venta descuenta uno, y la app te avisa qué se acaba."],
              [[["Your items", "Tus productos"], ["By category, with prices. Search by name or barcode.", "Por categoría, con precios. Busca por nombre o código."], None, "g-items-list-0"],
               [["Stock", "Inventario"], ["What's on the shelf, and what's low.", "Qué hay, y qué se está acabando."], None, "g-stock-home-0"],
               [["Price labels", "Etiquetas de precio"], ["Name, price and barcode, printed.", "Nombre, precio y código, impresos."], None, "g-items-label-0"]]),
            J(GETPAID, CARDS_TODAY, ["Cards, cash, EBT SNAP and tabs. The customer sees the total.", "Tarjeta, efectivo, EBT SNAP y fiado. El cliente ve el total."],
              [[["Charge", "Cobrar"], ["Card is the yellow button, cash the second.", "Tarjeta es el botón amarillo; efectivo, el segundo."], "g-disp-sale-0", "g-charge-0"],
               [["EBT SNAP", "EBT SNAP"], ["SNAP pays the SNAP items. The rest, any way.", "SNAP paga lo de SNAP. El resto, como quieran."], None, "g-ebt-0"],
               [["Tabs", "Fiado"], ["Clients you trust pay later.", "Los clientes de confianza pagan después."], None, "g-put-on-tab-0"]]),
            J(["Your team", "Tu equipo"], TEAM_H, ["Every cashier sells from their own phone, with only what you allow.", "Cada cajero vende desde su teléfono, con solo lo que permitas."],
              [[["The register on their phone", "La caja en su teléfono"], ["Scan and charge, nothing more unless you say so.", "Escanean y cobran, nada más si tú no lo dices."], None, "g-staff-register-0"], SHIFTS, PAYROLL]),
            J(["Sell online", "Vende en línea"], ["Your store, open online.", "Tu tienda, abierta en línea."], ["Your items and prices are already there. Clients order and pick up.", "Tus productos y precios ya están ahí. Los clientes piden y recogen."],
              [[["Your online store", "Tu tienda en línea"], ["Clients order and pick up.", "Los clientes piden y recogen."], None, "g-conn-online-0"],
               [["Deals on the display", "Ofertas en la pantalla"], ["Between sales, the display shows your deals.", "Entre ventas, la pantalla muestra tus ofertas."], "g-disp-idle-0", "g-disp-settings-2"],
               [["In your customers' app", "En la app de tus clientes"], ["Their tab, this week's deal and your shelves.", "Su fiado, la oferta de la semana y tus estantes."], None, "cust-shop-tab"]]),
            MONEY("g-ws-home-0", "mn-tr-one-corner"),
        ]},
    "trucks": {
        "slug": "food-trucks", "nav": "trucks", "feats": 38, "industry": "food-truck", "old": "platito",
        "plural": ["food trucks", "food trucks"], "h1": ["Food truck POS", "Punto de venta para food trucks"],
        "title": ["Food truck POS · Sell from your phone · Platata", "Sistema POS para food trucks · Vende desde tu teléfono · Platata"],
        "say": ["Sell from your truck, cart or stand with only your phone, and take cards today.", "Vende desde tu camión, carrito o puesto solo con tu teléfono, y acepta tarjetas hoy."],
        "short": ["Sell with only your phone, and take cards today.", "Vende solo con tu teléfono, y acepta tarjetas hoy."],
        "home": [[["Your phone is the register", "Tu teléfono es la caja"], ["Your items as big tiles. Your money right beside them.", "Tus productos en botones grandes. Tu dinero justo al lado."], None, "p-register-0", "p-workspace-0"],
                 [["Your money, on your phone", "Tu dinero, en tu teléfono"], ["Today's sales, every transfer to your bank, and funding.", "Las ventas de hoy, cada transferencia a tu banco y financiamiento."], None, "mn-tr-one-tacos"],
                 [["Take cards today", "Acepta tarjetas hoy"], ["They hold their card to your phone. No card machine.", "Acercan su tarjeta a tu teléfono. Sin terminal."], None, "p-card-wait-0"]],
        "jobs": [
            J(["Sell", "Vende"], ["Your phone is the register.", "Tu teléfono es la caja."], ["Your items as big tiles. Tap and it's on the sale.", "Tus productos en botones grandes. Toca y está en la venta."],
              [[["One tap per item", "Un toque por producto"], ["The ones that sell most come first.", "Los que más se venden van primero."], None, "p-register-0", "p-current-sale-0"],
               [["Tap to Pay on your phone", "Cobra con tu teléfono"], ["They hold the card to your phone. No card machine.", "Acercan la tarjeta a tu teléfono. Sin terminal."], None, "p-card-wait-0"],
               [["No internet at the stand?", "¿Sin internet en el puesto?"], ["Cash keeps working.", "El efectivo sigue funcionando."], None, "p-offline-0"]]),
            J(["Kitchen", "Cocina"], ["The cook sees it the moment you charge.", "El cocinero lo ve en cuanto cobras."], ["A spare phone in the kitchen is your kitchen screen.", "Un teléfono de sobra en la cocina es tu pantalla de cocina."],
              [[["What the cook sees", "Lo que ve el cocinero"], ["Each order with its time. A late one turns red.", "Cada pedido con su hora. Uno atrasado se pone rojo."], None, "p-kds-0"],
               [["Photo, then ready", "Foto y listo"], ["A photo of each order helps you win a card dispute.", "Una foto de cada pedido te ayuda a ganar un reclamo."], None, "p-kitchen-3"],
               [["History and recall", "Historial"], ["Bring an order back with one tap.", "Recupera un pedido con un toque."], None, "p-kitchen-5"]]),
            J(["Online and catering", "En línea y catering"], ["Orders while you cook.", "Pedidos mientras cocinas."], ["Clients scan your sign and pay on their phone. Uber Eats, DoorDash and catering too.", "Escanean tu letrero y pagan en su teléfono. Uber Eats, DoorDash y catering también."],
              [[["Self-order", "Autopedido"], ["They scan your sign, order and pay.", "Escanean tu letrero, piden y pagan."], None, "pr-selforder-intro-0"],
               [["Uber Eats and DoorDash", "Uber Eats y DoorDash"], ["Their orders land on your phone.", "Sus pedidos llegan a tu teléfono."], None, "pr-delivery-inbox-0"],
               [["Catering", "Catering"], ["A date, the guests and a deposit.", "La fecha, los invitados y un depósito."], None, "pcat-all-22"]]),
            J(["Regulars", "Clientes fieles"], ["Bring them back.", "Haz que vuelvan."], ["Holiday deals, member nights and points for what they spend.", "Ofertas festivas, noches de miembros y puntos por lo que gastan."],
              [[["Holiday deals", "Ofertas festivas"], ["It comes off by itself on the day.", "Se descuenta sola ese día."], None, "p-calendar-2"],
               [["Member nights", "Noches de miembros"], ["Regulars pay monthly for a night each week.", "Tus fieles pagan al mes por una noche cada semana."], None, "mn-all-01"],
               [["Points", "Puntos"], ["They earn when they pay.", "Ganan puntos al pagar."], None, "loy-1"]]),
            J(["Your team", "Tu equipo"], TEAM_H, ["Each cashier sells from their own phone, with only what you allow.", "Cada cajero vende desde su teléfono, con solo lo que permitas."],
              [[["Their phone", "Su teléfono"], ["The same register, with only what you allow.", "La misma caja, con solo lo que permitas."], None, "p-emp-register-0"], SHIFTS,
               [["Payroll", "Nómina"], ["Card tips are paid with the wages.", "Las propinas con tarjeta se pagan con el sueldo."], None, "pay-stub-0"]]),
            MONEY("p-workspace-0", "mn-tr-one-tacos", [["Food cost", "Costo de comida"], ["What each item costs you.", "Lo que te cuesta cada producto."], None, "pfh-all-06"]),
        ]},
}
TYPE_ORDER = ["restaurants", "services", "grocery", "trucks"]
HOME_KINDS = {"restaurants": ["burgers", "pizza-and-italian", "tacos-and-mexican", "cafes-and-coffee-shops", "bakeries-and-panaderias"]}

SVC_KIND_NAMES = {"beauty": ["Beauty", "Belleza"], "fitness": ["Fitness", "Fitness"], "kids-classes": ["Kids and classes", "Niños y clases"],
                  "home-services": ["Home services", "Servicios para el hogar"], "cleaning": ["Cleaning", "Limpieza"], "auto": ["Auto", "Autos"],
                  "repairs": ["Repairs", "Reparaciones"], "pets": ["Pets", "Mascotas"], "more": ["More services", "Más servicios"]}
# each grocery kind: its name, its sample shelf (exact names in the app's no-barcode list) and the portal's rate kind
GRO_KINDS = [["bodega", ["Bodega", "Bodega"], ["banana", "avocado", "lime", "tomato", "onion", "plantain", "cilantro", "queso fresco"], "bodega"],
             ["corner-store", ["Corner store", "Tienda de la esquina"], ["banana", "lime", "chocolate bar", "kettle corn", "orange juice", "iced coffee", "horchata", "lemonade"], "bodega"],
             ["farmers-market", ["Farmers market", "Mercado de productores"], ["peach", "tomato", "kale", "zucchini", "avocado", "cilantro", "sunflower", "onion"], "farmers-market"],
             ["bakery", ["Bakery", "Panadería"], ["French bread", "baguette", "croissant", "sourdough", "bagel", "carrot cake", "pound cake", "corn bread"], "bakery"],
             ["butcher", ["Butcher", "Carnicería"], ["chicken breast", "chicken thigh", "chicken wing", "pork chops", "pork loin", "pork shoulder", "pork ham", "chorizo"], "butcher"],
             ["deli", ["Deli", "Deli"], ["honey ham", "roast beef", "turkey breast", "corned beef", "mortadella", "provolone", "cream cheese", "chorizo"], "deli"]]
UNIT = {"weight": ["by the pound", "por libra"], "bunch": ["by the bunch", "por manojo"], "each": ["each", "por pieza"], "volume": ["by the cup", "por vaso"],
        "dozen": ["by the dozen", "por docena"], "slice": ["by the slice", "por rebanada"], "portion": ["by the portion", "por porción"]}

FEATURE_GROUPS = {"sell": ["Sell", "Vende"], "bar": ["Bar", "Barra"], "book": ["Book and stock", "Citas e inventario"], "plans": ["Plans", "Planes"],
                  "clients": ["Clients", "Clientes"], "team": ["Your team", "Tu equipo"], "phone": ["Business phone", "Teléfono del negocio"],
                  "run": ["Your money", "Tu dinero"], "shop": ["Your setup", "Tu configuración"]}
FEATURE_GROUPS_BY_TYPE = {"grocery": {"book": ["Items and stock", "Productos e inventario"]}, "trucks": {"book": ["Your menu", "Tu menú"]},
                          "services": {"book": ["Bookings", "Citas"]}}

# ── Hardware, Compare, Switching, Themes (the approved pages, rounds 20-28) ──
HW_TABS = {"tablets": ["Tablets", "Tabletas"], "kitchen": ["Kitchen", "Cocina"], "display": ["Customer screen", "Pantalla cliente"], "printers": ["Printers", "Impresoras"],
           "kprinters": ["Kitchen printers", "Impresoras cocina"], "drawers": ["Cash drawers", "Cajones"], "scanners": ["Scanners", "Escáneres"], "scales": ["Scales", "Básculas"],
           "setups": ["All-in-one", "Todo en uno"]}
Q = ["Quote", "Cotización"]
PLAN149 = ["$149 plan", "plan de $149"]
BUNDLE = ["+ $50 bundle", "+ $50 paquete"]
CMP_FEATS = [[["The register, every feature", "La caja, todas las funciones"], ["$149 plan", "plan de $149"], ["$69 and up", "desde $69"], ["$55 a station", "$55 por estación"]],
             [["Kitchen screen", "Pantalla de cocina"], ["+ $20 a screen", "+ $20 por pantalla"], Q, Q], [["Self-order", "Autopedido"], ["+ $99 a kiosk", "+ $99 por quiosco"], Q, Q],
             [["Scan to pay", "Escanea y paga"], PLAN149, Q, Q], [["Online store", "Tienda en línea"], PLAN149, Q, BUNDLE],
             [["Shifts and scheduling", "Turnos y horarios"], PLAN149, Q, Q], [["Loyalty and deals", "Lealtad y ofertas"], PLAN149, Q, BUNDLE],
             [["Gift cards", "Tarjetas de regalo"], PLAN149, Q, Q], [["Bookings", "Citas"], PLAN149, Q, Q], [["Stock", "Inventario"], PLAN149, Q, Q],
             [["Advanced reports", "Reportes avanzados"], PLAN149, Q, Q]]
CMP_TOTALS = [["Platata", "$0"], ["Square", "$268"], ["Toast", "$69+"], ["SpotOn", "$105+"]]
YES = ["Yes", "Sí"]
NA = ["Not available", "No disponible"]
CMP_CARDS = {
    "pay": {"lead": ["Payroll, by itself. A month.", "Nómina sola. Al mes."], "cards": [
        {"n": "Platata", "me": 1, "t": "$29.99", "lines": [[["Each paycheck by bank", "Cada pago por banco"], "+ $6"], [["Paid by check", "Pago con cheque"], "+ $0"]]},
        {"n": "Square", "t": "$35", "lines": [[["Each person paid", "Cada persona pagada"], "+ $6"]]},
        {"n": "Toast", "t": "$90", "lines": [[["Each employee", "Cada empleado"], "+ $9"]], "u": ["Only with their register", "Solo con su caja"]},
        {"n": "SpotOn", "na": Q, "lines": [[["Partner payroll", "Nómina de un socio"], ""]]}]},
    "phone": {"lead": ["Your own business number. A month.", "Tu propio número de negocio. Al mes."], "cards": [
        {"n": "Platata", "me": 1, "t": "$29.99", "lines": [[["Calls and texts", "Llamadas y textos"], YES], [["Rings your team's phones", "Suena en los teléfonos de tu equipo"], YES]]},
        {"n": "Square", "na": ["Texts only", "Solo textos"], "lines": [[["Price", "Precio"], "$10"], [["Calls", "Llamadas"], "No"]]},
        {"n": "Toast", "na": NA}, {"n": "SpotOn", "na": NA}]},
}
CMP_ONLY = [[["Pick your card company", "Elige tu compañía de tarjetas"], ["Compare offers. Take the best.", "Compara ofertas. Quédate con la mejor."], "root"],
            [["Many funders", "Muchos financiadores"], ["They each lend only their own money.", "Cada uno presta solo su propio dinero."], ""],
            [["Your own phones", "Tus propios teléfonos"], ["No devices to buy from us.", "Sin equipos que comprarnos."], ""],
            [["A real business line", "Una línea de negocio de verdad"], ["Calls and texts on your team's phones.", "Llamadas y textos en los teléfonos de tu equipo."], ""],
            [["Holiday themes", "Temas festivos"], ["Your shop dresses up all year.", "Tu negocio se viste de fiesta todo el año."], ""],
            [["Switch in an afternoon", "Cámbiate en una tarde"], ["Bring your items and clients.", "Trae tus productos y clientes."], ""]]
SWITCH_STEPS = [[["Download from Toast or Square", "Descarga de Toast o Square"], ["Square: Item library › Export. Toast: Menu manager › Export. Then your customers.", "Square: Biblioteca de artículos › Exportar. Toast: Menu manager › Exportar. Luego tus clientes."]],
                [["Bring it into Platata", "Tráelo a Platata"], ["Open Bring your business and pick the files. Platata reads every column.", "Abre Trae tu negocio y elige los archivos. Platata lee cada columna."]],
                [["Take cards today", "Acepta tarjetas hoy"], ["Your items, prices and clients are in. Your past sales stay as history.", "Tus productos, precios y clientes ya están. Tus ventas pasadas quedan como historial."]]]
SWITCH_WITH = [["Your items, prices, sizes and categories", "Tus productos, precios, tamaños y categorías"], ["Your clients (names, phones, emails)", "Tus clientes (nombres, teléfonos, correos)"],
               ["Your team list", "La lista de tu equipo"], ["Your past sales (kept as history)", "Tus ventas pasadas (como historial)"]]
SWITCH_ASK = [["Gift card numbers and balances (their support)", "Números y saldos de tarjetas de regalo (su soporte)"], ["Loyalty points and store credit", "Puntos de lealtad y crédito de tienda"],
              ["Saved cards (they move to your new card company, never to us)", "Tarjetas guardadas (pasan a tu nueva compañía de tarjetas, nunca a nosotros)"],
              ["Item choices and their prices (set them in Platata)", "Opciones de productos y sus precios (configúralas en Platata)"]]
TH_TABS = [["year", ["181 holidays a year", "181 días festivos al año"]], ["day", ["On the day", "Ese día"]], ["pick", ["Your pick", "Tú eliges"]],
           ["deals", ["Holiday deals", "Ofertas festivas"]], ["web", ["Your website", "Tu sitio web"]], ["all", ["Every holiday", "Cada día festivo"]]]
MON = {"Nov": ["Nov", "nov"], "Dec": ["Dec", "dic"], "Jan": ["Jan", "ene"], "Feb": ["Feb", "feb"], "Mar": ["Mar", "mar"], "May": ["May", "may"], "Jun": ["Jun", "jun"],
       "Jul": ["Jul", "jul"], "Sep": ["Sep", "sep"], "Oct": ["Oct", "oct"]}
BIG = [["Nov", "Thanksgiving", "Acción de Gracias"], ["Dec", "Hanukkah", "Janucá"], ["Dec", "Christmas", "Navidad"], ["Dec", "Kwanzaa", "Kwanzaa"], ["Dec", "New Year's Eve", "Fin de Año"],
       ["Jan", "MLK Day", "Día de MLK"], ["Feb", "Valentine's Day", "San Valentín"], ["Mar", "St. Patrick's Day", "San Patricio"], ["Mar", "Easter", "Pascua"], ["Mar", "Eid al-Fitr", "Eid al-Fitr"],
       ["May", "Cinco de Mayo", "Cinco de Mayo"], ["May", "Mother's Day", "Día de las Madres"], ["Jun", "Juneteenth", "Juneteenth"], ["Jun", "Father's Day", "Día del Padre"],
       ["Jul", "July 4th", "4 de julio"], ["Sep", "Labor Day", "Día del Trabajo"], ["Oct", "Halloween", "Halloween"], ["Nov", "Veterans Day", "Día de los Veteranos"]]
DEC = {1: ["World AIDS Day", "Día Mundial del Sida"], 2: ["Mutt Day", "Día del Perro Mestizo"], 5: ["Hanukkah", "Janucá"], 7: ["Letter Writing Day", "Día de Escribir Cartas"],
       11: ["Mountain Day", "Día de las Montañas"], 13: ["Violin Day", "Día del Violín"], 16: ["Las Posadas", "Las Posadas"], 17: ["Wright Brothers Day", "Día de los Hermanos Wright"],
       20: ["Human Solidarity Day", "Día de la Solidaridad"], 21: ["Winter Solstice", "Solsticio de invierno"], 24: ["Happy Holidays Eve", "Nochebuena"], 25: ["Happy Holidays", "Felices fiestas"],
       26: ["Kwanzaa", "Kwanzaa"], 28: ["Card Playing Day", "Día de los Juegos de Cartas"], 31: ["New Year's Eve", "Fin de Año"]}
WEEK = [["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"]]
TH_ALL = [["ex-hanukkah", ["Hanukkah · Dec 5", "Janucá · 5 dic"]], ["ex-holidays", ["Christmas · Dec 25", "Navidad · 25 dic"]], ["ex-nye", ["New Year's Eve · Dec 31", "Fin de Año · 31 dic"]],
          ["ex-valentines", ["Valentine's Day · Feb 14", "San Valentín · 14 feb"]], ["ex-july4", ["July 4th", "4 de julio"]], ["ex-halloween", ["Halloween · Oct 31", "Halloween · 31 oct"]]]
THEME_IMAGES = ["tg-sale", "tg-display-L", "tg-display-D", "tg-kitchen-L", "tg-kitchen-D", "tg-locked", "tg-look1-L", "tg-look1-D", "tg-look2-L", "tg-look2-D",
                "tg-look3-L", "tg-look3-D"] + [x[0] + m for x in TH_ALL for m in ("-L", "-D")]


def screens():
    """Every app screen a page shows (make_data.py copies exactly these, light and dark)."""
    out = set()
    for t in TYPES.values():
        for part in t["home"] + [p for j in t["jobs"] for p in j["items"]]:
            out.update(k for k in part[2:] if k)
        out.update(t.get("stage", []))
    return sorted(out)
