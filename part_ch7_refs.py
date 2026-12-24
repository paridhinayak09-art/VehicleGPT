"""Chapter 7 and References of the VehicleGPT internship report."""


def build(w):
    # ================================================================ CHAPTER 7
    w.h1("CHAPTER 7: CONCLUSION & FUTURE SCOPE")
    w.h2("7.1 Conclusion")
    w.p(
        "This internship project delivered VehicleGPT, a local and offline-first assistant for "
        "vehicle telemetry. The work covered the full path from data generation to a grounded "
        "answer. A SUMO scenario with 300 simulated vehicles produced 157,013 telemetry rows. A "
        "software simulation engine produced live virtual CAN-FD frames and SOME/IP notifications "
        "for up to 20 simulated vehicles. All sources entered one validated ingestion service and "
        "one SQLite database."
    )
    w.p(
        "On top of this data, the FastAPI backend maps natural-language questions to allowlisted "
        "plans and executes only parameterized, read-only SQL. Answers are built from retrieved "
        "rows, carry their mode and evidence, and fall back to an honest message when a question "
        "is out of scope. An optional local model adapter can rephrase an answer only if it "
        "introduces no new numbers, and it is disabled by default. The React dashboard brings the "
        "chat, vehicle explorer, simulation controls and CAN frame monitor into one interface."
    )
    w.p(
        "The objectives listed in Chapter 4 were met. The layered design works end to end, the "
        "protocol encoders and decoders follow the documented frame layouts, the ingestion path "
        "rejects invalid batches, and the automated suite of 75 tests passes. The project also "
        "shows the limits of its own claims: all telemetry is synthetic, no physical CAN interface "
        "or ECU is used, and no model runs unless the user configures a local endpoint. This "
        "honesty is a design feature, not a weakness, because it teaches the difference between "
        "measured data and simulated data."
    )
    w.h2("7.2 Limitations")
    w.bullet("Simulated data only: the CAN, CAN-FD and SOME/IP frames are generated in software, and the vehicle data comes from a SUMO traffic model.")
    w.bullet("Finite question vocabulary: the deterministic planner supports a broad but limited set of intents and phrasings.")
    w.bullet("One-level follow-up context: \u201cits\u201d or \u201cthat vehicle\u201d resolves to the last named vehicle in the same conversation id, but deep multi-hop references are not tracked.")
    w.bullet("Single-user local design: there is no login, because the server binds only to the loopback address.")
    w.h2("7.3 Future Scope")
    w.bullet("Real CAN hardware: add a SocketCAN or a USB-CAN adapter behind the existing adapter interface, so the same decoder works with a physical bus.")
    w.bullet("DBC file support: load standard CAN database (DBC) files so signal names, scaling and byte order come from the file instead of a demo mapping.")
    w.bullet("Richer simulation: add lane changes, congestion, braking profiles and sensor noise, and compare the synthetic traces with real drive logs.")
    w.bullet("Deeper conversation context: track several vehicles and metrics per conversation and allow multi-step comparative analyses.")
    w.bullet("Better local models: test small quantised models on the same hardware and measure the grounded-answer acceptance rate of the numeric guard.")
    w.bullet("Export and reporting: allow the user to export a query, its plan and its evidence as a PDF or CSV report.")
    w.bullet("Access control and packaging: add optional authentication and a one-command installer for classroom deployment.")

    # ================================================================ REFERENCES
    w.h1("REFERENCES")
    refs = [
        "Robert Bosch GmbH. CAN Specification, Version 2.0. Stuttgart: Robert Bosch GmbH, 1991.",
        "ISO 11898-1:2015. Road vehicles \u2014 Controller area network (CAN) \u2014 Part 1: Data link layer and physical signalling. International Organization for Standardization, 2015.",
        "ISO 11898-2:2016. Road vehicles \u2014 Controller area network (CAN) \u2014 Part 2: High-speed medium access unit. International Organization for Standardization, 2016.",
        "Robert Bosch GmbH. CAN with Flexible Data-Rate Specification, Version 1.0. Stuttgart: Robert Bosch GmbH, 2012.",
        "AUTOSAR. SOME/IP Protocol Specification (Release R22-11). AUTOSAR Partnership, 2022.",
        "ISO 15765-4:2021. Road vehicles \u2014 Diagnostic communication over Controller Area Network (DoCAN) \u2014 Part 4: Requirements for emissions-related systems. ISO, 2021.",
        "P. A. Lopez, M. Behrisch, L. Bieker-Walz, J. Erdmann, Y.-P. Flotterod, R. Hilbrich, L. Lucken, J. Rummel, P. Wagner and E. WieBner. Microscopic Traffic Simulation using SUMO. In Proceedings of the 21st IEEE International Conference on Intelligent Transportation Systems (ITSC), pages 2575-2582, 2018.",
        "B. Qin, B. Hui, L. Wang, M. Yang, J. Li, B. Li, X. Geng, R. Cao, J. Sun, X. Li, D. Li, K. Sun and T. Liu. A Survey on Text-to-SQL Parsing: Concepts, Methods, and Future Directions. IEEE Transactions on Knowledge and Data Engineering, 34(9), 2022.",
        "H. Touvron, T. Lavril, G. Izacard, X. Martinet, M.-A. Lachaux, T. Lacroix, B. Roziere, N. Goyal, E. Hambro, F. Azhar, A. Rodriguez, A. Joulin, E. Grave and G. Lample. LLaMA: Open and Efficient Foundation Language Models. arXiv preprint arXiv:2302.13971, 2023.",
        "Ollama. Ollama: Get up and running with large language models locally. Documentation, https://ollama.com (accessed December 2026).",
        "D. R. Hipp. SQLite: A self-contained, serverless, zero-configuration SQL database engine. Documentation, https://www.sqlite.org (accessed December 2026).",
        "G. Combs. Wireshark Network Protocol Analyzer. Open-source project, https://www.wireshark.org (accessed December 2026).",
        "Linux Kernel Documentation. SocketCAN \u2014 Controller Area Network support. https://docs.kernel.org/networking/can.html (accessed December 2026).",
        "S. Ramirez. FastAPI Documentation. https://fastapi.tiangolo.com (accessed December 2026).",
        "Meta Open Source. React Documentation. https://react.dev (accessed December 2026).",
        "E. You. Vite: Next Generation Frontend Tooling. https://vite.dev (accessed December 2026).",
        "Eclipse SUMO Development Team. SUMO User Documentation. https://sumo.dlr.de/docs (accessed December 2026).",
    ]
    for i, ref in enumerate(refs, 1):
        w.numbered(f"[{i}]  {ref}")
