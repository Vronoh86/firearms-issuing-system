# firearms-issuing-system
# Police Firearms Issuing System (PFIS)

## 1. Project Overview

The Police Firearms Issuing System (PFIS) is an academic Python software-engineering project developed to demonstrate modular programming, data structures, algorithms, graphical user interfaces and data persistence.

The project explores how structured software design can support the organisation and auditing of fictional records within a simulated institutional environment.

It provides two application interfaces:
- Command-Line Interface (CLI)
- Graphical User Interface (GUI)

The project is intended strictly for academic demonstration and software-engineering evaluation.

## 2. Project Objectives

The main objectives are to:

- Demonstrate modular software development using Python.
- Apply appropriate data structures and algorithms.
- Demonstrate separation of application logic and presentation.
- Explore data validation and persistence.
- Develop both command-line and graphical interfaces.
- Evaluate software functionality through automated testing.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.9+ | Primary programming language |
| Tkinter | Graphical user interface |
| JSON | Local data persistence |
| Python unittest | Automated testing |
| Git | Version control |
| GitHub | Source-code repository |
| Visual Studio Code | Development environment |

The project uses Python's standard library and does not require external pip packages according to its technical report.

## 4. Software Architecture

The application follows a modular architecture designed to separate presentation components from shared application logic.

The two interfaces are:
- `app_cli.py`
- `app_gui.py`

The shared application components are organised into a core package containing models, algorithms, enumerations, services and persistence components.

## 5. System Requirements

- Python 3.9 or later.
- Windows 10/11, Linux or macOS.
- Tkinter support for the graphical interface.
- Visual Studio Code (recommended).
- Git for version control (optional).

## 6. Installation and Setup

1. Install Python 3.9 or later.
2. Obtain the project source files.
3. Open the project directory in Visual Studio Code.
4. Confirm that Python and Tkinter are available.
5. Review the project documentation before running the academic demonstration.

## 7. Testing and Evaluation

The technical report documents thirteen automated test scenarios covering data validation, application logic, algorithm behaviour and persistence.

The report records all thirteen scenarios as passing.

Testing was conducted using Python's built-in unittest framework.

## 8. Limitations

The project is an academic prototype and is not designed or approved for operational deployment.

Its documented limitations include:
- Local JSON-based persistence.
- Limited concurrent-access support.
- No implemented cryptographic role-based access control.
- Manual data entry.
- No distributed application architecture.

The prototype should not be used to manage real operational records or make real-world decisions.

## 9. Future Development

Potential academic improvements include:
- Improved software testing and code coverage.
- Stronger data protection.
- Improved interface accessibility.
- Better modular documentation.
- Evaluation of alternative persistence architectures.

## 10. Academic Acknowledgement

This project was developed as part of an academic software-engineering assessment.

Generative AI assistance was used in accordance with the project's stated academic integrity requirements. The original technical report should be consulted for the detailed acknowledgement of development and review contributions.

## 11. Author

**Project:** Police Firearms Issuing System (PFIS)  
**Language:** Python  
**Project Type:** Academic Software Engineering Demonstration

