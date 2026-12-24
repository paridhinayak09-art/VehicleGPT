"""Chapters 1 to 4 of the VehicleGPT internship report."""


def build(w):
    # ================================================================ CHAPTER 1
    w.h1("CHAPTER 1: INTRODUCTION", page_break=False)
    w.h2("1.1 Overview")
    w.p(
        "Modern vehicles continuously generate measurements. Speed, engine speed, pedal position, "
        "brake pressure, battery temperature and acceleration are recorded many times per second. "
        "This stream of time-stamped values is called vehicle telemetry. Engineers use it to study "
        "traffic behaviour, check control logic and test diagnostic functions. In a laboratory or "
        "college project, the same kind of data can be studied using traffic simulation software, "
        "without the cost and risk of a real test vehicle."
    )
    w.p(
        "Getting useful answers from telemetry data is not easy for a non-programmer. The data is "
        "stored in tables, and the user must know the schema and write SQL queries or Python scripts "
        "to compare vehicles or find the fastest record. VehicleGPT reduces this gap. It is a local "
        "web application that accepts a plain English question, converts it into a safe structured "
        "query plan, runs the query on a local SQLite database and returns an answer that is built "
        "only from the retrieved rows."
    )
    w.h2("1.2 Background")
    w.p(
        "In a real vehicle, electronic control units (ECUs) exchange data over a Controller Area "
        "Network (CAN) bus. A CAN frame carries an identifier and a short data field. CAN with "
        "Flexible Data-Rate (CAN-FD) keeps the same idea but allows longer payloads and a higher data "
        "rate in the data phase. Higher-level automotive middleware such as SOME/IP carries service "
        "notifications over Ethernet. In this project these protocols are simulated in software, "
        "so that a student can test frame encoding, decoding and ingestion end to end."
    )
    w.p(
        "The baseline dataset of the project comes from an Eclipse SUMO micro-traffic simulation. "
        "The scenario has one road network and 300 simulated vehicles over 0 to 300 seconds of "
        "simulation time. Every second, observed vehicles report their speed, acceleration, road "
        "and lane. The exported data has 157,013 rows and 95 road or lane pairs. A second, live "
        "source is a software simulation engine written for the project. It generates virtual CAN-FD "
        "frames and other signals for 1 to 20 simulated vehicles at a configurable interval."
    )
    w.h2("1.3 The VehicleGPT System")
    w.p(
        "VehicleGPT is an offline-first assistant with three layers. The presentation layer is a "
        "React 19 and Vite 7 single-page application. It provides four views: Assistant Chat, "
        "Vehicle Data Explorer, Simulation Control Center and CAN Frame Monitor. The API layer is "
        "a FastAPI application that binds only to 127.0.0.1 on port 8000 and accepts requests only "
        "from the local Vite origin. The service layer holds the query planner, the read-only SQL "
        "executor, the telemetry services, the ingestion service and the protocol adapters. All "
        "data is stored in one SQLite file, data/vehiclegpt.db."
    )
    w.p(
        "The query pipeline is the core of the assistant. A question is first mapped to a "
        "structured plan such as intent, vehicle ids, metric, threshold and direction. The plan is "
        "checked against an allowlist. If the plan is valid, the executor runs a parameterized SQL "
        "statement on a connection with PRAGMA query_only = ON. The answer text is then generated "
        "from the returned rows. Questions outside the supported vocabulary fall back to a rule "
        "engine and finally to an honest message that says the question cannot be answered with "
        "the available data. No number is invented."
    )
    w.h2("1.4 Key Features")
    w.bullet("Conversational querying: natural-language questions about counts, averages, extremes, comparisons, thresholds and per-vehicle records, with follow-up context per conversation id.")
    w.bullet("Grounded answers: every reply reports its mode, and rule-based answers carry evidence such as the executed plan and row count.")
    w.bullet("Live virtual CAN bus: a software engine encodes five CAN-FD frames per vehicle per tick, decodes them and stores both the signals and the raw frame payloads.")
    w.bullet("SOME/IP and CSV adapters: simulated SOME/IP notifications and recorded CSV files enter the same validated ingestion endpoint.")
    w.bullet("Interactive dashboard: statistics cards, vehicle search, time-series charts, simulation controls and a CAN frame table.")
    w.bullet("Honest AI boundary: an optional OpenAI-compatible model adapter is disabled by default and never writes SQL or new numbers.")
    w.h2("1.5 Organisation of the Report")
    w.p(
        "Chapter 2 reviews the literature on CAN and CAN-FD, SOME/IP, SUMO, telemetry analysis "
        "tools, text-to-SQL and local language models. Chapter 3 states the problem and its "
        "significance. Chapter 4 lists the objectives. Chapter 5 presents the project design, "
        "including the layered model, data pipeline, database schema, CAN frame layout and "
        "dashboard views. Chapter 6 covers the hardware and software implementation and the test "
        "results. Chapter 7 gives the conclusion and future scope, followed by the references."
    )

    # ================================================================ CHAPTER 2
    w.h1("CHAPTER 2: LITERATURE SURVEY")
    w.h2("2.1 In-Vehicle Communication Protocols")
    w.p(
        "The Controller Area Network was published by Bosch in 1991 as a serial bus for automotive "
        "control. It uses multi-master arbitration with 11-bit or 29-bit identifiers and an 8-byte "
        "payload. The international standard ISO 11898-1 defines the data link layer, and ISO "
        "11898-2 defines the high-speed physical layer. Its low cost and deterministic priority "
        "handling made it the standard in-vehicle network."
    )
    w.p(
        "Bosch released the CAN-FD specification in 2012, later standardised in ISO 11898-1:2015. "
        "CAN-FD keeps arbitration compatible with classic CAN but adds a flexible data phase. A "
        "bit-rate switch (BRS) flag raises the data-phase speed, and the payload can grow up to 64 "
        "bytes. This helps when signals must be sent faster or in larger groups. VehicleGPT uses "
        "an 11-bit identifier, an 8-byte payload and the bit-rate switch flag to model this format."
    )
    w.p(
        "For service-oriented communication over Ethernet, AUTOSAR defines SOME/IP. A SOME/IP "
        "message has a 16-byte header with service id, method or event id, length, client id, "
        "session id, protocol version, interface version, message type and return code, followed "
        "by the payload. Event notifications carry measurement values with a float payload in many "
        "demonstrators. The project follows this layout for its simulated SOME/IP adapter."
    )
    w.p(
        "In production vehicles, diagnostic access to these networks follows standards such as "
        "ISO 15765-4 and SAE J1979 (OBD-II). These standards define request and response frames on "
        "the CAN bus. They assume a physical interface and a real ECU, which this academic project "
        "does not include. The project therefore emulates the frame level in software and states "
        "clearly that the data is simulated."
    )
    w.p(
        "Linux SocketCAN provides a socket-based API for CAN devices, and tools such as Wireshark "
        "can capture and decode CAN traffic. These tools are strong for raw packet inspection, but "
        "they expect a hardware interface or a capture file and do not provide a natural-language "
        "question and answer layer over the data."
    )
    w.h2("2.2 Traffic Simulation with Eclipse SUMO")
    w.p(
        "Eclipse SUMO (Simulation of Urban MObility) is an open-source microscopic traffic "
        "simulator. Lopez et al. (2018) describe its network import, route handling, vehicle "
        "car-following models and output options. SUMO can save per-vehicle state each second as "
        "an XML or CSV output, which makes it a practical source of realistic synthetic telemetry. "
        "VehicleGPT uses a small SUMO scenario with one road network, 300 vehicles, a 300-second "
        "window and a one-second step. The scenario also has a repair script that fixes timestamp "
        "ordering before import. The advantage of SUMO is repeatability: every run produces the "
        "same measurable dataset without safety risk."
    )
    w.h2("2.3 Telemetry and CAN Analysis Tools")
    w.p(
        "Commercial analysers such as Vector CANalyzer and the open-source SAVVY-CAN project are "
        "used to view, filter and plot CAN messages. They offer strong signal decoding and bus "
        "statistics. However, they need CAN hardware or log files, they are built for engineers "
        "who understand CAN identifiers and DBC files, and they do not store long-term history in "
        "a queryable database for non-technical users. Cloud telemetry platforms add dashboards "
        "and alerts, but they usually depend on an internet connection and a paid subscription. "
        "VehicleGPT fills the gap for a teaching lab: it runs on one laptop, with no cloud "
        "dependency, and combines frame-level simulation, storage, charts and a chat interface."
    )
    w.h2("2.4 Natural-Language Database Interfaces and Text-to-SQL")
    w.p(
        "Text-to-SQL systems map a natural-language question to a SQL query. Qin et al. (2022) "
        "survey the field and divide it into semantic parsing approaches and deep-learning "
        "approaches, and they highlight the difficulty of ambiguous questions and unseen database "
        "schemas. A general model that writes free SQL is risky for a database that must stay "
        "unchanged. One wrong statement can drop a table or read too much data. A safer pattern is "
        "to restrict the model or rules to a fixed vocabulary of intents and to generate SQL only "
        "from validated templates with bound parameters. VehicleGPT follows this restricted pattern: "
        "the planner returns a structured plan and the executor contains the only SQL statements."
    )
    w.h2("2.5 Large Language Models and Local Inference")
    w.p(
        "Large language models (LLMs) such as LLaMA by Touvron et al. (2023) show strong language "
        "understanding at different parameter sizes. Small open models can now run on a student "
        "laptop through local runtimes such as Ollama. Local inference keeps data private, works "
        "without internet and has no per-query cost. The main risks are hallucination and "
        "inconsistent numbers. Research on retrieval-augmented and grounded generation addresses "
        "this by giving the model only verified context. VehicleGPT applies the same idea: a "
        "configured model may only choose an allowlisted plan or rephrase a grounded answer, and a "
        "programmatic check rejects any rephrased answer whose numbers are not present in the "
        "original grounded text. With no endpoint configured, the system stays fully deterministic "
        "and reports mode as rule_based."
    )
    w.h2("2.6 Web Technologies for Local Dashboards")
    w.p(
        "FastAPI is a modern Python web framework with automatic validation through Pydantic and "
        "automatic API documentation. React and Vite provide a fast development loop and a "
        "component model for interactive dashboards. SQLite is a single-file relational database "
        "that needs no server. The combination is well suited to a portable local application: "
        "the backend runs on 127.0.0.1, the frontend development server proxies API calls, and the "
        "database file can be inspected with any SQLite client."
    )
    w.h2("2.7 Comparative Analysis")
    w.table(
        ["Tool / Approach", "Live frame decode", "History database", "Natural-language query", "Offline / local", "Cost"],
        [
            ["Commercial CAN analysers", "Yes (needs hardware)", "Limited", "No", "Yes", "High licence"],
            ["Wireshark / SocketCAN tools", "Yes", "No", "No", "Yes", "Free"],
            ["Cloud telemetry platforms", "Yes (gateway)", "Yes", "Some", "No", "Subscription"],
            ["Free text-to-SQL with an LLM", "No", "Depends", "Yes", "Optional", "Free / API cost"],
            ["VehicleGPT (this project)", "Simulated in software", "Yes (SQLite)", "Yes, grounded", "Yes", "Free"],
        ],
        widths=[1.55, 1.05, 0.9, 1.0, 0.85, 0.85], font_size=9,
        caption="Table 2.1: Comparison of existing approaches with VehicleGPT",
    )
    w.h2("2.8 Research Gap")
    w.p(
        "The literature and the tool survey show three gaps. First, most telemetry tools are built "
        "for specialists and do not allow plain-language questions. Second, free text-to-SQL "
        "systems are powerful but unsafe for a fixed teaching database without strict plan "
        "validation. Third, few low-cost projects combine a protocol-level simulation (CAN, CAN-FD "
        "and SOME/IP), durable storage and a dashboard that marks all data as simulated. This "
        "project addresses these gaps with a small, safe and fully local architecture."
    )

    # ================================================================ CHAPTER 3
    w.h1("CHAPTER 3: PROBLEM FORMULATION")
    w.h2("3.1 Need and Significance")
    w.p(
        "Vehicle telemetry is central to automotive engineering education. Students must "
        "understand how a signal is encoded in a frame, how it is stored, and how engineers "
        "extract knowledge from it. In a typical lab, these three ideas are taught with separate "
        "tools: one tool for CAN, another for databases, and a third for charts. This separation "
        "hides the data flow, and a student without SQL knowledge cannot easily ask questions "
        "such as \u201cWhich vehicle was the fastest?\u201d or \u201cCompare the average speeds of "
        "vehicles 1 and 2.\u201d Hardware CAN labs also need costly adapters and real vehicles, "
        "which limits how often a student can experiment."
    )
    w.p(
        "A second problem is trust. A language model that answers freely can produce incorrect "
        "numbers or run unsafe queries. A useful assistant must be grounded: every number in an "
        "answer must come from a recorded row, and every query must be read-only and validated. "
        "The significance of this work is a single low-cost system that shows the complete path "
        "from simulated frames to a grounded answer, while being transparent about its limits."
    )
    w.h2("3.2 Problem Statement")
    w.p(
        "Design and implement a local, offline-first assistant that (a) generates and decodes "
        "simulated vehicle telemetry in CAN-FD and SOME/IP form, (b) stores it in a local "
        "relational database with validation, (c) answers natural-language questions using a "
        "validated query plan and read-only SQL, and (d) presents results in an interactive "
        "dashboard that clearly labels all data as simulated. The assistant must never invent "
        "numbers, never execute model-written SQL, and must answer honestly when a question is "
        "outside its supported vocabulary."
    )

    # ================================================================ CHAPTER 4
    w.h1("CHAPTER 4: OBJECTIVES OF PROPOSED WORK")
    w.p("The objectives of this internship project are:")
    w.numbered("1. To collect and prepare a vehicle telemetry dataset from an Eclipse SUMO simulation scenario, with verified timestamps and 300 simulated vehicles.")
    w.numbered("2. To design a layered software architecture with a React dashboard, a FastAPI backend and a local SQLite database.")
    w.numbered("3. To build a software-only virtual CAN and CAN-FD frame encoder and decoder for speed, engine speed, battery temperature, accelerator pedal and brake pressure.")
    w.numbered("4. To add a SOME/IP notification adapter and a recorded CSV adapter that deliver data through one validated ingestion service.")
    w.numbered("5. To implement a natural-language query pipeline that maps questions to an allowlisted plan and executes only parameterized, read-only SQL.")
    w.numbered("6. To integrate an optional local model provider that can rephrase grounded answers only when no new numbers are introduced.")
    w.numbered("7. To provide an interactive dashboard with chat, vehicle explorer, live simulation controls and a CAN frame monitor.")
    w.numbered("8. To verify the system with automated tests covering the API, planner, CAN simulation and CAN monitor.")
    w.p(
        "The scope of the work is a local teaching tool on a single computer. Real CAN hardware, "
        "real ECU communication and real camera data are outside the scope and are not claimed.",
        space_after=0,
    )
