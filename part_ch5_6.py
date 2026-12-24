"""Chapters 5 and 6 of the VehicleGPT internship report."""
from pathlib import Path

FIG = Path(__file__).resolve().parent / "figures"
SHOTS = Path(__file__).resolve().parent.parent / "frontend" / "ui-screens"


def build(w):
    # ================================================================ CHAPTER 5
    w.h1("CHAPTER 5: PROJECT DESIGN")
    w.h2("5.1 Design Approach")
    w.p(
        "VehicleGPT is a software product, so it has no physical 3D part to dimension. The design "
        "model in this chapter therefore follows the intent of the report format in software "
        "terms. Section 5.2 gives a three-dimensional layered view of the whole system and a "
        "dimension table with the measured size of each layer. Sections 5.3 to 5.6 give the "
        "architecture, pipeline, database and protocol designs with their exact bit-level and "
        "field-level dimensions. Section 5.7 gives the simulation equations, and Section 5.8 shows "
        "the user-facing views of the product."
    )
    w.figure(FIG / "fig_iso_layers.png",
             "Figure 5.1: Three-dimensional layered view of the VehicleGPT system design")
    w.table(
        ["Layer / Component", "Measured dimension", "Value"],
        [
            ["Presentation layer", "Source files / components", "10 JSX files, 8 components, 1,493-line stylesheet"],
            ["Presentation layer", "Views", "4 views (Chat, Vehicle Data, Simulation, CAN Monitor)"],
            ["API layer", "Endpoints exposed", "19 endpoints (app.py, version 0.2.0)"],
            ["Service layer", "Backend Python source", "about 4,700 lines across 18 modules"],
            ["Tests", "Automated test cases", "75 tests in 4 test files (all passing)"],
            ["Data layer", "Database file size", "about 402 MB, 5 tables"],
            ["Data layer", "Records stored", "157,013 telemetry rows; 502,678 signal rows; 401 events"],
            ["Protocol layer", "CAN-FD frame", "11-bit ID, DLC 8 bytes, 5 arbitration IDs (0x100-0x104)"],
            ["Protocol layer", "SOME/IP frame", "16-byte header + 4-byte float payload, 3 event IDs"],
        ],
        widths=[1.55, 1.75, 2.95], font_size=9.5,
        caption="Table 5.1: System dimension table",
    )

    w.h2("5.2 System Architecture")
    w.p(
        "The architecture has four layers. The presentation layer holds the React single-page "
        "application. The API layer is the FastAPI application in app.py, which handles request "
        "validation, CORS and error mapping. The service layer groups the assistant pipeline, the "
        "simulation and ingestion services, and the data services. The data layer holds the SQLite "
        "database and the offline data sources. The frontend talks to the backend only over JSON "
        "on the local loopback interface."
    )
    w.figure(FIG / "fig_architecture.png", "Figure 5.2: Layered system architecture of VehicleGPT")

    w.h2("5.3 Query Pipeline Design")
    w.p(
        "The assistant service first resolves the conversation context for the given "
        "conversation_id. It then maps the question to a structured plan. For example, the "
        "question \u201cCompare the average speeds of vehicles 1 and 2\u201d becomes the plan "
        "intent = compare_vehicle_speeds, vehicle_ids = [1, 2], metric = average_speed. The "
        "planner validates every field against an allowlist. The plan executor is the only module "
        "that turns a plan into SQL; it uses bound parameters and an aggregated query on a "
        "connection with PRAGMA query_only = ON. The answer is composed only from the returned "
        "rows. When a model provider is configured, it may rephrase the answer, but a number guard "
        "accepts the rephrasing only if every number in it already exists in the grounded text."
    )
    w.figure(FIG / "fig_pipeline.png", "Figure 5.3: Query-to-answer pipeline with grounding and validation")

    w.h2("5.4 Database Design")
    w.p(
        "The database is a single SQLite file with five main tables. The telemetry table stores "
        "the SUMO rows: vehicle id, simulation time in seconds, speed in km/h, acceleration in "
        "m/s\u00b2, road id, lane id and type. The vehicle_signals table stores normalised live "
        "signals from all sources, with a metadata JSON field that keeps protocol details such as "
        "arbitration id, DLC and payload hex. The vehicle_events table stores simulated event "
        "records such as object detections and diagnostic checks. Chat history and conversation "
        "state are stored in the last two tables, so follow-up questions survive a page reload "
        "for the same conversation id."
    )
    w.figure(FIG / "fig_schema.png", "Figure 5.4: Logical database schema of data/vehiclegpt.db")

    w.h2("5.5 Protocol Design: Simulated CAN-FD and SOME/IP")
    w.p(
        "The CAN adapter defines five demo arbitration identifiers. Each frame has an 8-byte "
        "payload in CAN-FD mode with the bit-rate switch flag set, or in classic CAN mode without "
        "it. Values are scaled to integers with big-endian packing in the data field, as shown in "
        "Table 5.2. The decoder reverses the scaling and stores the frame metadata together with "
        "the signal value. The SOME/IP adapter uses service id 0x1234, client id 0x0001 and "
        "notification message type 0x02. Its events are 0x8001 vehicle_speed (km/h), 0x8002 "
        "engine_torque (Nm) and 0x8003 coolant_temperature (\u00b0C), each with a 4-byte float payload."
    )
    w.figure(FIG / "fig_can_frame.png", "Figure 5.5: Simulated CAN-FD frame layout and signal mapping")
    w.table(
        ["Arbitration ID", "Signal", "Payload bytes", "Scaling / unit", "Range"],
        [
            ["0x100", "vehicle_speed", "2 (unsigned, big-endian)", "value / 10, km/h", "0 - 6553.5 km/h"],
            ["0x101", "engine_rpm", "2 (unsigned, big-endian)", "value as integer, rpm", "0 - 65535 rpm"],
            ["0x102", "battery_temperature", "2 (signed, big-endian)", "value / 10, \u00b0C", "-3276.8 - 3276.7 \u00b0C"],
            ["0x103", "accelerator_pedal", "1 (unsigned)", "value as integer, %", "0 - 100 %"],
            ["0x104", "brake_pressure", "2 (unsigned, big-endian)", "value / 10, bar", "0 - 6553.5 bar"],
        ],
        widths=[0.95, 1.35, 1.55, 1.35, 1.05], font_size=9,
        caption="Table 5.2: CAN-FD signal mapping used by the software simulator",
    )

    w.h2("5.6 Simulation Engine Design")
    w.p(
        "The central simulation engine runs a background worker thread with four explicit states: "
        "stopped, running, paused and stopping, plus an error state that records the last "
        "failure. Configuration is allowed only while stopped. The user can set the number of "
        "vehicles from 1 to 20 and the interval from 0.5 to 60 seconds. On each tick the engine "
        "computes the following values for vehicle index i at tick t, with phase = 0.15 \u00b7 t + i:"
    )
    w.table(
        ["Signal", "Equation", "Unit"],
        [
            ["Speed", "clamp(45 + 20 \u00b7 sin(phase), 0, 120)", "km/h"],
            ["Engine speed", "max(700, 850 + 55 \u00b7 speed)", "rpm"],
            ["Acceleration", "3 \u00b7 cos(phase)", "m/s\u00b2"],
            ["Accelerator pedal", "clamp(45 + 35 \u00b7 sin(phase), 0, 100)", "%"],
            ["Brake percent", "clamp(20 - 20 \u00b7 sin(phase), 0, 100)", "%"],
            ["Brake pressure", "brake percent \u00b7 0.05", "bar"],
            ["Battery temperature", "28 + 4 \u00b7 sin(phase / 5)", "\u00b0C"],
        ],
        widths=[1.5, 3.4, 1.1], font_size=9.5,
        caption="Table 5.3: Telemetry equations of the simulation engine",
    )
    w.p(
        "Five of these values are packed into virtual CAN-FD frames and decoded back into "
        "vehicle_speed, engine_rpm, battery_temperature, accelerator_pedal and brake_pressure. "
        "Seven more signals (acceleration, engine_torque, coolant_temperature, state_of_charge, "
        "steering_angle, gear and fuel_efficiency) are added directly with their protocol tags. "
        "Every tenth tick adds a simulated object-detection event, and every fifteenth tick adds "
        "a diagnostic event. A single batch has at most 20 \u00d7 (12 signals + 2 events) = 280 records."
    )

    w.h2("5.7 User Interface Design")
    w.p(
        "The dashboard has a dark theme with a left sidebar. The sidebar shows the New Chat button, "
        "the dashboard navigation, recent persisted questions and the backend connection status. "
        "The main area changes with the selected view. The screenshot in Figure 5.6 shows the "
        "Assistant Chat view with four statistic cards (300 vehicles, 157,013 telemetry records, "
        "5.26 km/h average speed and 62.22 km/h maximum speed), a welcome message and the question "
        "input box."
    )
    w.figure(SHOTS / "01-initial.png", "Figure 5.6: Assistant Chat view (initial screen)", width=5.9)
    w.p(
        "The comparison view in Figure 5.7 shows how the assistant answers a comparison question. "
        "Each answer card is marked as rule-based and shows its evidence tag, so the user can see "
        "that the answer came from an executed plan. The Vehicle Data Explorer in Figure 5.8 "
        "shows the details of one selected vehicle: record count, average, minimum and maximum "
        "speed, average acceleration, time range, road and lane count, and the controls for "
        "speed and acceleration time-series charts."
    )
    w.figure(SHOTS / "03-comparison.png", "Figure 5.7: Assistant Chat view with a comparison answer", width=5.9)
    w.figure(SHOTS / "10-vehicle-detail.png", "Figure 5.8: Vehicle Data Explorer detail view", width=5.9)

    # ================================================================ CHAPTER 6
    w.h1("CHAPTER 6: HARDWARE & SOFTWARE IMPLEMENTATION")
    w.h2("6.1 Hardware Requirements")
    w.p(
        "No external hardware is required. The project was developed and tested on a standard "
        "Windows laptop. The same code runs on Linux and macOS because all services are standard "
        "Python and Node.js processes. Table 6.1 lists the hardware used and the recommended "
        "minimum."
    )
    w.table(
        ["Component", "Minimum", "Used in this work"],
        [
            ["Processor", "Intel/AMD dual-core, 2 GHz", "Modern x64 laptop processor"],
            ["Memory (RAM)", "4 GB", "8 GB or more recommended with a local model"],
            ["Storage", "1 GB free disk space", "About 2.5 GB with models and backups (not needed to run)"],
            ["Display", "1366 \u00d7 768", "Full HD (1920 \u00d7 1080)"],
            ["CAN interface", "Not required (simulated)", "None; frames are generated in software"],
            ["Network", "None (localhost only)", "Loopback 127.0.0.1 for frontend and backend"],
        ],
        widths=[1.3, 2.15, 2.85], font_size=9.5,
        caption="Table 6.1: Hardware requirements",
    )

    w.h2("6.2 Software Requirements")
    w.table(
        ["Software / Library", "Version", "Purpose in the project"],
        [
            ["Python", "3.12+ (tested on 3.14)", "Backend runtime"],
            ["FastAPI", "0.121.1", "REST API, validation, automatic docs"],
            ["Uvicorn (standard)", "0.41.0", "ASGI server on 127.0.0.1:8000"],
            ["Pydantic", "2.12.3", "Request and response schemas"],
            ["SQLite (Python sqlite3)", "built-in", "Single-file local database"],
            ["pytest", "8.4.2", "Automated test runner"],
            ["httpx", "0.28.1", "HTTP client used by the API tests"],
            ["Node.js and npm", "18+", "Frontend build tooling"],
            ["React / React DOM", "19.2", "User interface components"],
            ["Vite", "7", "Development server (port 5173) and build"],
            ["lucide-react", "0.545", "Dashboard icons"],
            ["Eclipse SUMO", "optional", "Only to regenerate the SUMO dataset"],
            ["Ollama or compatible server", "optional", "Local model endpoint (disabled by default)"],
        ],
        widths=[1.85, 1.5, 2.95], font_size=9.5,
        caption="Table 6.2: Software requirements",
    )

    w.h2("6.3 Module Implementation")
    w.table(
        ["File / Module", "Role"],
        [
            ["app.py", "FastAPI entry point: 19 endpoints, CORS for the two local Vite origins, error mapping to 503"],
            ["backend/planner.py", "Maps text and follow-up context to a structured plan; allowlist validation"],
            ["backend/plan_executor.py", "Only module that converts a valid plan to parameterized, read-only SQL"],
            ["backend/assistant_service.py", "Conversation context, history storage, grounded answer composition"],
            ["backend/model_provider.py", "Optional OpenAI-compatible adapter; numeric guard; disabled by default"],
            ["backend/telemetry_service.py", "Read-only queries for stats, vehicle lists, detail and time series"],
            ["backend/historical_query_service.py", "Historical queries over recorded telemetry"],
            ["backend/query_telemetry.py", "Legacy rule engine used as a fallback layer"],
            ["backend/ingestion_service.py", "Validates, de-duplicates and stores batches of signals and events"],
            ["backend/event_store.py", "Database connection helper and schema setup"],
            ["backend/simulation_engine.py", "Threaded live simulation with start, pause, resume and stop controls"],
            ["backend/can_adapter.py", "Software CAN / CAN-FD frame encoder, decoder and CLI tool"],
            ["backend/someip_adapter.py", "Simulated SOME/IP notification encoder, decoder and CLI tool"],
            ["backend/recorded_csv_adapter.py", "Imports recorded CSV telemetry through the ingestion service"],
            ["backend/schemas.py", "Pydantic request and response models and field limits"],
            ["frontend/src/App.jsx", "Dashboard shell and view switching"],
            ["frontend/src/components/", "Sidebar, ChatWindow, ChatMessage, MessageInput, StatsCards, VehicleExplorer, SimulationControlCenter, CanFrameMonitor"],
            ["frontend/src/api/client.js", "Single API client module for all backend calls"],
            ["simulator/", "SUMO network, routes, configuration, telemetry collection and timestamp repair"],
        ],
        widths=[1.9, 4.4], font_size=9,
        caption="Table 6.3: Main source modules and their roles",
    )

    w.h2("6.4 API Implementation")
    w.p(
        "The API accepts a question of 1 to 500 characters and an optional conversation id of up "
        "to 64 characters, matched against a strict pattern. Invalid input returns 422, an unknown "
        "vehicle returns 404, and a missing or unavailable database returns 503 without a stack "
        "trace. CORS allows only http://localhost:5173 and http://127.0.0.1:5173. Table 6.4 lists "
        "the main endpoints."
    )
    w.table(
        ["Method", "Path", "Purpose"],
        [
            ["GET", "/ and /health", "Service information and database health probe"],
            ["GET", "/api/stats", "Totals, average speed and time range"],
            ["GET", "/api/vehicles", "Paginated vehicle list with per-vehicle statistics"],
            ["GET", "/api/vehicles/{id}", "Detail statistics for one vehicle"],
            ["GET", "/api/vehicles/{id}/timeseries", "Recorded speed and acceleration samples for charts"],
            ["POST", "/api/ask (and /ask)", "Natural-language question, returns answer with mode and evidence"],
            ["GET, DELETE", "/api/history", "Read or clear persisted chat history"],
            ["POST", "/api/ingest", "Store a validated batch of up to 500 signal or event records"],
            ["GET", "/api/simulation/status", "Current simulation state, tick and last result"],
            ["POST", "/api/simulation/configure, start, pause, resume, stop", "Control the live simulation engine"],
            ["GET", "/api/simulation/can-frames", "Most recent decoded virtual CAN frames"],
        ],
        widths=[0.85, 2.25, 3.2], font_size=9,
        caption="Table 6.4: Main API endpoints",
    )

    w.h2("6.5 Testing and Results")
    w.p(
        "The project uses pytest with 4 test files and 75 test cases. The full run passed with "
        "75 passed in 16.13 seconds (Table 6.5). The tests cover response schemas, validation "
        "errors, planner intents and follow-ups, CAN frame encoding and decoding, simulated "
        "signal generation and the CAN frame endpoint. The live database contains 157,013 "
        "telemetry rows for 300 vehicles, 502,678 normalised signal rows, 401 events, 20 chat "
        "history rows and 5 conversation state rows."
    )
    w.table(
        ["Test file", "Focus", "Result"],
        [
            ["tests/test_api.py", "API contracts, errors, history, stats and vehicle queries", "Passing"],
            ["tests/test_planner.py", "Intent mapping, plan validation, follow-up context", "Passing"],
            ["tests/test_can_simulation.py", "Simulation engine states, tick output and frame encoding", "Passing"],
            ["tests/test_can_monitor.py", "CAN frame monitor endpoint and payload fields", "Passing"],
            ["Total", "75 automated tests", "75 passed"],
        ],
        widths=[1.5, 3.5, 1.1], font_size=9.5,
        caption="Table 6.5: Automated test results",
    )
    w.p(
        "Table 6.6 shows real answers produced by the running rule-based pipeline. The answer text "
        "comes from SQL against the recorded database; no number is hard-coded in the answer code."
    )
    w.table(
        ["Question", "Answer produced by VehicleGPT", "Mode / evidence"],
        [
            ["What is the average speed?",
             "Average recorded speed: 5.26 km/h",
             "rule_based; intent=avg_speed_all"],
            ["Compare the average speeds of vehicles 1 and 2.",
             "Vehicle 1: average 39.18 km/h, maximum 46.92 km/h, 53 records. Vehicle 2: average 44.24 km/h, maximum 50.46 km/h, 64 records. Vehicle 2 recorded the higher average speed (+5.06 km/h).",
             "rule_based; intent=compare_vehicle_speeds; vehicles=1,2; row_count=2"],
            ["Which vehicle was the fastest and what speed did it reach?",
             "Fastest observed vehicle: 269, recorded speed: 62.22 km/h.",
             "rule_based; intent=fastest_vehicle; row_count=1"],
            ["Summarize the available telemetry data.",
             "157,013 records for 300 simulated SUMO vehicles, 1 s to 1171 s, 95 road+lane pairs; speed 0.0-62.22 km/h (average 5.26 km/h); acceleration -4.5 to 2.6 m/s\u00b2. All values are simulated SUMO telemetry.",
             "rule_based; intent=data_summary"],
        ],
        widths=[1.5, 3.25, 1.55], font_size=8.5,
        caption="Table 6.6: Sample questions and grounded answers",
    )

    w.h2("6.6 How to Run the Application")
    w.p("Install the backend dependencies with python -m pip install -r requirements.txt and the "
        "frontend dependencies with npm install inside the frontend folder. Start the backend with "
        "python -m uvicorn app:app --host 127.0.0.1 --port 8000 and the frontend with npm run dev "
        "inside the frontend folder. Then open http://localhost:5173 in a browser. The backend "
        "only reads data/vehiclegpt.db at startup and never recreates it. To rebuild the database "
        "from the CSV file by hand, run python backend/import_telemetry.py.")
    w.p(
        "To use an optional local model, set the environment variables VHGPT_LLM_BASE_URL, "
        "VHGPT_LLM_API_KEY and VHGPT_LLM_MODEL before starting the backend. Without these "
        "variables the assistant runs in deterministic rule_based mode and makes no network calls."
    )
