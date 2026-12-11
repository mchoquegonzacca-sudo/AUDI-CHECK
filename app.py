"""
SIG Audit · Auditoría de Sistemas de Gestión Integrados
ISO 9001:2015 · ISO 14001:2015 · ISO 45001:2018

Ejecutar localmente:  streamlit run app.py
"""
import base64
import datetime as dt
import html
import json
import re

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="SIG Audit · ISO 9001 | 14001 | 45001", page_icon="🛡️",
                   layout="wide", initial_sidebar_state="expanded")



# ======================================================================
# DATOS ISO
"""
Estructura de cláusulas (4 a 10) y preguntas de verificación específicas para:
  - ISO 9001:2015  Sistema de Gestión de la Calidad
  - ISO 14001:2015 Sistema de Gestión Ambiental
  - ISO 45001:2018 Sistema de Gestión de Seguridad y Salud en el Trabajo

Las preguntas se redactaron a partir de los requisitos ("debe") de cada
subcláusula de la norma correspondiente. Son distintas para cada norma.
"""

CLAUSES = {
    "4": "Contexto de la organización",
    "5": "Liderazgo",
    "6": "Planificación",
    "7": "Apoyo",
    "8": "Operación",
    "9": "Evaluación del desempeño",
    "10": "Mejora",
}

# ---------------------------------------------------------------------------
# ISO 9001:2015
# ---------------------------------------------------------------------------
_ISO9001 = [
    ("4.1", "Comprensión de la organización y de su contexto", [
        "¿La organización ha determinado las cuestiones externas e internas pertinentes a su propósito y dirección estratégica que afectan su capacidad para lograr los resultados previstos del SGC (p. ej., mediante análisis FODA o PESTEL)?",
        "¿Se realiza seguimiento y revisión periódica de la información sobre estas cuestiones externas e internas y se deja evidencia de su actualización?",
    ]),
    ("4.2", "Comprensión de las necesidades y expectativas de las partes interesadas", [
        "¿Se han identificado las partes interesadas pertinentes al SGC que pueden afectar la capacidad de proporcionar regularmente productos y servicios que satisfagan los requisitos del cliente?",
        "¿Se han determinado los requisitos pertinentes de dichas partes interesadas y se realiza su seguimiento y revisión?",
    ]),
    ("4.3", "Determinación del alcance del sistema de gestión de la calidad", [
        "¿El alcance del SGC está disponible como información documentada e indica los tipos de productos y servicios cubiertos, considerando las cuestiones de 4.1 y los requisitos de 4.2?",
        "¿Se justifican los requisitos de la norma declarados como no aplicables y se demuestra que no afectan la conformidad de los productos y servicios ni el aumento de la satisfacción del cliente?",
    ]),
    ("4.4", "Sistema de gestión de la calidad y sus procesos", [
        "¿Se han determinado los procesos necesarios para el SGC, sus entradas, salidas, secuencia e interacción (p. ej., mapa de procesos, fichas de caracterización)?",
        "¿Se han asignado para cada proceso responsables, criterios, métodos e indicadores de desempeño que aseguren su operación y control eficaces?",
        "¿Se mantiene y conserva información documentada para apoyar la operación de los procesos y tener confianza en que se realizan según lo planificado?",
    ]),
    ("5.1.1", "Liderazgo y compromiso – Generalidades", [
        "¿La alta dirección asume la responsabilidad y la obligación de rendir cuentas con relación a la eficacia del SGC?",
        "¿La alta dirección asegura que la política y los objetivos de la calidad sean compatibles con el contexto y la dirección estratégica, y que los requisitos del SGC se integren en los procesos de negocio?",
        "¿La alta dirección promueve el uso del enfoque a procesos y del pensamiento basado en riesgos?",
    ]),
    ("5.1.2", "Enfoque al cliente", [
        "¿La alta dirección asegura que se determinan, comprenden y cumplen regularmente los requisitos del cliente y los legales y reglamentarios aplicables?",
        "¿Se mantiene el enfoque en el aumento de la satisfacción del cliente y se abordan los riesgos y oportunidades que pueden afectar la conformidad de productos y servicios?",
    ]),
    ("5.2.1", "Establecimiento de la política de la calidad", [
        "¿La política de la calidad es apropiada al propósito y contexto de la organización, proporciona un marco para establecer los objetivos de la calidad e incluye el compromiso de cumplir los requisitos aplicables y de mejora continua del SGC?",
    ]),
    ("5.2.2", "Comunicación de la política de la calidad", [
        "¿La política de la calidad está disponible como información documentada y se comunica, entiende y aplica dentro de la organización?",
        "¿La política de la calidad está disponible para las partes interesadas pertinentes, según corresponda?",
    ]),
    ("5.3", "Roles, responsabilidades y autoridades en la organización", [
        "¿Se han asignado, comunicado y entendido las responsabilidades y autoridades para los roles pertinentes del SGC (organigrama, MOF, perfiles de puesto)?",
        "¿Se ha asignado la responsabilidad y autoridad para informar a la alta dirección sobre el desempeño del SGC y las oportunidades de mejora, y para asegurar que se promueva el enfoque al cliente?",
    ]),
    ("6.1.1", "Acciones para abordar riesgos y oportunidades – Determinación", [
        "¿Se han determinado los riesgos y oportunidades que es necesario abordar para asegurar que el SGC logre sus resultados previstos, considerando las cuestiones de 4.1 y los requisitos de 4.2?",
        "¿Existe una metodología definida para identificar y valorar los riesgos y oportunidades de la calidad (p. ej., matriz de riesgos por proceso)?",
    ]),
    ("6.1.2", "Acciones para abordar riesgos y oportunidades – Planificación", [
        "¿Se han planificado acciones para abordar los riesgos y oportunidades y se han integrado e implementado en los procesos del SGC?",
        "¿Se evalúa la eficacia de las acciones tomadas y estas son proporcionales al impacto potencial en la conformidad de productos y servicios?",
    ]),
    ("6.2.1", "Objetivos de la calidad", [
        "¿Se han establecido objetivos de la calidad para las funciones, niveles y procesos pertinentes, coherentes con la política, medibles y pertinentes a la conformidad de productos y servicios y al aumento de la satisfacción del cliente?",
        "¿Los objetivos de la calidad son objeto de seguimiento, se comunican y se actualizan según corresponda?",
    ]),
    ("6.2.2", "Planificación para lograr los objetivos de la calidad", [
        "¿Para cada objetivo de la calidad se ha determinado qué se va a hacer, qué recursos se requerirán, quién será responsable, cuándo se finalizará y cómo se evaluarán los resultados?",
    ]),
    ("6.3", "Planificación de los cambios", [
        "¿Los cambios en el SGC se llevan a cabo de manera planificada, considerando su propósito y consecuencias potenciales, la integridad del SGC, la disponibilidad de recursos y la asignación o reasignación de responsabilidades?",
    ]),
    ("7.1.1", "Recursos – Generalidades", [
        "¿Se han determinado y proporcionado los recursos necesarios para el SGC, considerando las capacidades y limitaciones de los recursos internos existentes y lo que se necesita obtener de proveedores externos?",
    ]),
    ("7.1.2", "Personas", [
        "¿Se dispone de las personas necesarias para la implementación eficaz del SGC y para la operación y control de sus procesos?",
    ]),
    ("7.1.3", "Infraestructura", [
        "¿Se ha determinado, proporcionado y mantenido la infraestructura necesaria (edificios, equipos, software, transporte, TIC) para la operación de los procesos y lograr la conformidad de productos y servicios?",
        "¿Existe un programa de mantenimiento preventivo de la infraestructura y equipos con registros de su ejecución?",
    ]),
    ("7.1.4", "Ambiente para la operación de los procesos", [
        "¿Se ha determinado, proporcionado y mantenido el ambiente necesario (factores sociales, psicológicos y físicos como temperatura, iluminación, humedad o higiene) para la operación de los procesos y lograr la conformidad de productos y servicios?",
    ]),
    ("7.1.5", "Recursos de seguimiento y medición", [
        "¿Los recursos de seguimiento y medición son adecuados para el tipo específico de actividades y se mantienen para asegurar su idoneidad continua para su propósito?",
        "Cuando la trazabilidad de las mediciones es un requisito, ¿los equipos se calibran o verifican a intervalos especificados contra patrones trazables, se identifican para conocer su estado y se protegen contra ajustes, daños o deterioro?",
        "¿Se determina si la validez de los resultados de medición previos se ha visto afectada cuando se detecta que un equipo no es apto para su propósito, y se toman las acciones adecuadas?",
    ]),
    ("7.1.6", "Conocimientos de la organización", [
        "¿Se han determinado, mantenido y puesto a disposición los conocimientos necesarios para la operación de los procesos y lograr la conformidad de productos y servicios (lecciones aprendidas, know-how, manuales técnicos)?",
        "¿Se ha definido cómo adquirir o acceder a los conocimientos adicionales necesarios frente a necesidades y tendencias cambiantes?",
    ]),
    ("7.2", "Competencia", [
        "¿Se ha determinado la competencia necesaria (educación, formación, experiencia) de las personas que realizan trabajos que afectan el desempeño y la eficacia del SGC?",
        "¿Se toman acciones para adquirir la competencia necesaria (capacitación, tutoría, reasignación, contratación) y se evalúa la eficacia de dichas acciones?",
        "¿Se conserva información documentada apropiada como evidencia de la competencia del personal?",
    ]),
    ("7.3", "Toma de conciencia", [
        "¿Las personas que trabajan bajo el control de la organización son conscientes de la política y los objetivos de la calidad pertinentes, de su contribución a la eficacia del SGC y de las implicaciones de no cumplir sus requisitos?",
    ]),
    ("7.4", "Comunicación", [
        "¿Se han determinado las comunicaciones internas y externas pertinentes al SGC, indicando qué, cuándo, a quién, cómo y quién comunica (p. ej., matriz de comunicaciones)?",
    ]),
    ("7.5.1", "Información documentada – Generalidades", [
        "¿El SGC incluye la información documentada requerida por la norma ISO 9001 y la que la organización ha determinado como necesaria para la eficacia del sistema?",
    ]),
    ("7.5.2", "Creación y actualización", [
        "¿Al crear y actualizar la información documentada se asegura su identificación y descripción (título, fecha, autor, código), su formato y medio apropiados, y su revisión y aprobación en cuanto a idoneidad y adecuación?",
    ]),
    ("7.5.3", "Control de la información documentada", [
        "¿La información documentada está disponible e idónea para su uso donde y cuando se necesite, y está adecuadamente protegida contra pérdida de confidencialidad, uso inadecuado o pérdida de integridad?",
        "¿Se controlan la distribución, acceso, recuperación, almacenamiento, preservación, control de cambios (versiones), conservación y disposición, incluida la información documentada de origen externo?",
    ]),
    ("8.1", "Planificación y control operacional", [
        "¿Se planifican, implementan y controlan los procesos necesarios para cumplir los requisitos de productos y servicios, estableciendo criterios para los procesos y para la aceptación de los productos y servicios?",
        "¿Se controlan los cambios planificados, se revisan las consecuencias de los cambios no previstos y se asegura el control de los procesos contratados externamente?",
    ]),
    ("8.2.1", "Comunicación con el cliente", [
        "¿La comunicación con los clientes incluye información sobre productos y servicios, tratamiento de consultas, contratos o pedidos y sus cambios, retroalimentación (incluidas las quejas), manipulación de la propiedad del cliente y acciones de contingencia?",
    ]),
    ("8.2.2", "Determinación de los requisitos para los productos y servicios", [
        "¿Se definen los requisitos para los productos y servicios, incluidos los legales y reglamentarios aplicables y los que la organización considera necesarios, y la organización puede cumplir con las declaraciones acerca de los productos y servicios que ofrece?",
    ]),
    ("8.2.3", "Revisión de los requisitos para los productos y servicios", [
        "¿Antes de comprometerse a suministrar productos y servicios se revisan los requisitos especificados por el cliente (incluidas las actividades de entrega y posteriores), los no establecidos pero necesarios, los de la organización y los legales aplicables?",
        "¿Se conserva información documentada sobre los resultados de la revisión y sobre cualquier requisito nuevo para los productos y servicios?",
    ]),
    ("8.2.4", "Cambios en los requisitos para los productos y servicios", [
        "¿Cuando se cambian los requisitos para los productos y servicios se modifica la información documentada pertinente y se informa a las personas correspondientes?",
    ]),
    ("8.3.1", "Diseño y desarrollo – Generalidades", [
        "¿Se ha establecido, implementado y mantenido un proceso de diseño y desarrollo adecuado para asegurar la posterior provisión de productos y servicios? (Si fue excluido del alcance, marque «No aplica» y justifique).",
    ]),
    ("8.3.2", "Planificación del diseño y desarrollo", [
        "¿Al planificar el diseño y desarrollo se determinan las etapas, revisiones, verificaciones y validaciones requeridas, las responsabilidades, los recursos y la necesidad de involucrar a clientes y usuarios?",
    ]),
    ("8.3.3", "Entradas para el diseño y desarrollo", [
        "¿Se determinan los requisitos esenciales para el diseño (funcionales y de desempeño, legales, normas o códigos de prácticas, consecuencias potenciales de fallar) y se conserva información documentada sobre las entradas?",
    ]),
    ("8.3.4", "Controles del diseño y desarrollo", [
        "¿Se aplican controles (revisiones, verificaciones y validaciones) para asegurar que los resultados del diseño cumplen los requisitos de entrada y que los productos y servicios resultantes satisfacen el uso previsto, conservando registros de estas actividades?",
    ]),
    ("8.3.5", "Salidas del diseño y desarrollo", [
        "¿Las salidas del diseño y desarrollo cumplen los requisitos de entrada, son adecuadas para los procesos posteriores e incluyen o hacen referencia a los requisitos de seguimiento, medición y criterios de aceptación?",
    ]),
    ("8.3.6", "Cambios del diseño y desarrollo", [
        "¿Los cambios hechos durante o después del diseño y desarrollo se identifican, revisan y controlan, conservando información sobre los cambios, los resultados de las revisiones, las autorizaciones y las acciones para prevenir impactos adversos?",
    ]),
    ("8.4.1", "Control de los procesos, productos y servicios suministrados externamente – Generalidades", [
        "¿Se determinan y aplican criterios para la evaluación, selección, seguimiento del desempeño y reevaluación de los proveedores externos, y se conserva información documentada de estas actividades?",
    ]),
    ("8.4.2", "Tipo y alcance del control", [
        "¿Se definen los controles a aplicar a los proveedores externos y a sus salidas (inspección de recepción, verificación, ensayos) en función de su impacto potencial en la capacidad de cumplir los requisitos del cliente?",
    ]),
    ("8.4.3", "Información para los proveedores externos", [
        "¿Se comunican a los proveedores externos los requisitos de los productos y servicios, la aprobación de métodos y equipos, la competencia requerida, las interacciones, el control y seguimiento de su desempeño y las verificaciones previstas?",
    ]),
    ("8.5.1", "Control de la producción y de la provisión del servicio", [
        "¿La producción y provisión del servicio se realiza en condiciones controladas: información documentada de las características, recursos de medición adecuados, actividades de seguimiento en etapas apropiadas, infraestructura adecuada y personal competente?",
        "¿Se validan y revalidan periódicamente los procesos cuyas salidas no pueden verificarse mediante seguimiento o medición posterior, y se implementan acciones para prevenir errores humanos?",
    ]),
    ("8.5.2", "Identificación y trazabilidad", [
        "¿Se identifican las salidas y su estado respecto a los requisitos de seguimiento y medición, y se controla la identificación única cuando la trazabilidad es un requisito (lotes, números de serie)?",
    ]),
    ("8.5.3", "Propiedad perteneciente a los clientes o proveedores externos", [
        "¿Se identifica, verifica, protege y salvaguarda la propiedad de clientes o proveedores externos (materiales, equipos, datos personales, propiedad intelectual) y se informa al propietario en caso de pérdida, deterioro o uso inadecuado?",
    ]),
    ("8.5.4", "Preservación", [
        "¿Se preservan las salidas durante la producción y prestación del servicio (identificación, manipulación, control de la contaminación, embalaje, almacenamiento, transporte y protección)?",
    ]),
    ("8.5.5", "Actividades posteriores a la entrega", [
        "¿Se cumplen los requisitos para las actividades posteriores a la entrega (garantía, mantenimiento, servicio técnico), considerando los requisitos legales, las consecuencias no deseadas, la vida útil y la retroalimentación del cliente?",
    ]),
    ("8.5.6", "Control de los cambios", [
        "¿Se revisan y controlan los cambios en la producción o provisión del servicio, conservando información documentada que describa los resultados de la revisión, las personas que autorizan el cambio y las acciones necesarias?",
    ]),
    ("8.6", "Liberación de los productos y servicios", [
        "¿Se implementan disposiciones planificadas en las etapas adecuadas para verificar que se cumplen los requisitos de los productos y servicios antes de su liberación al cliente?",
        "¿Se conserva información documentada de la liberación, con evidencia de conformidad con los criterios de aceptación y trazabilidad a la(s) persona(s) que autoriza(n) la liberación?",
    ]),
    ("8.7", "Control de las salidas no conformes", [
        "¿Las salidas no conformes se identifican y controlan para prevenir su uso o entrega no intencionada (corrección, segregación, contención, devolución, información al cliente, concesión)?",
        "¿Se conserva información documentada que describa la no conformidad, las acciones tomadas, las concesiones obtenidas y la autoridad que decide la acción?",
    ]),
    ("9.1.1", "Seguimiento, medición, análisis y evaluación – Generalidades", [
        "¿Se ha determinado qué necesita seguimiento y medición, los métodos, cuándo se lleva a cabo y cuándo se analizan y evalúan los resultados (indicadores de desempeño de los procesos)?",
    ]),
    ("9.1.2", "Satisfacción del cliente", [
        "¿Se realiza el seguimiento de la percepción de los clientes sobre el grado en que se cumplen sus necesidades y expectativas (encuestas, retroalimentación, análisis de quejas y reclamos)?",
        "¿Se han determinado métodos para obtener, realizar el seguimiento y revisar esta información, y se toman acciones con base en sus resultados?",
    ]),
    ("9.1.3", "Análisis y evaluación", [
        "¿Se analizan y evalúan los datos para valorar la conformidad de productos y servicios, la satisfacción del cliente, el desempeño del SGC, la eficacia de la planificación, de las acciones sobre riesgos y oportunidades y el desempeño de los proveedores externos?",
    ]),
    ("9.2.1", "Auditoría interna – Generalidades", [
        "¿Se llevan a cabo auditorías internas a intervalos planificados para determinar si el SGC es conforme con los requisitos de la organización y de la norma ISO 9001, y si se implementa y mantiene eficazmente?",
    ]),
    ("9.2.2", "Programa de auditoría interna", [
        "¿Existe un programa de auditoría que considere la importancia de los procesos, los cambios que afectan a la organización y los resultados de auditorías previas, con criterios y alcance definidos para cada auditoría?",
        "¿Los auditores se seleccionan asegurando objetividad e imparcialidad, los resultados se informan a la dirección pertinente y se conserva información documentada del programa y sus resultados?",
    ]),
    ("9.3.1", "Revisión por la dirección – Generalidades", [
        "¿La alta dirección revisa el SGC a intervalos planificados para asegurar su conveniencia, adecuación, eficacia y alineación continuas con la dirección estratégica de la organización?",
    ]),
    ("9.3.2", "Entradas de la revisión por la dirección", [
        "¿La revisión por la dirección considera el estado de las acciones previas, los cambios en las cuestiones externas e internas, la satisfacción del cliente, el logro de objetivos, el desempeño de los procesos, las no conformidades, los resultados de auditorías, el desempeño de proveedores, la adecuación de recursos y la eficacia de las acciones sobre riesgos?",
    ]),
    ("9.3.3", "Salidas de la revisión por la dirección", [
        "¿Las salidas de la revisión incluyen decisiones y acciones sobre oportunidades de mejora, necesidades de cambio en el SGC y necesidades de recursos, y se conserva información documentada como evidencia?",
    ]),
    ("10.1", "Mejora – Generalidades", [
        "¿Se determinan y seleccionan oportunidades de mejora e implementan acciones para cumplir los requisitos del cliente y aumentar su satisfacción, mejorando productos y servicios, corrigiendo efectos no deseados y mejorando el desempeño del SGC?",
    ]),
    ("10.2.1", "No conformidad y acción correctiva", [
        "Ante una no conformidad (incluidas las quejas), ¿se reacciona para controlarla y corregirla, se analizan sus causas (p. ej., 5 porqués, Ishikawa) y se determina si existen o pueden ocurrir no conformidades similares?",
        "¿Se implementan las acciones necesarias, se revisa su eficacia y, si es necesario, se actualizan los riesgos y oportunidades o se realizan cambios en el SGC?",
    ]),
    ("10.2.2", "Información documentada de no conformidades y acciones correctivas", [
        "¿Se conserva información documentada como evidencia de la naturaleza de las no conformidades, las acciones tomadas y los resultados de las acciones correctivas?",
    ]),
    ("10.3", "Mejora continua", [
        "¿Se mejora continuamente la conveniencia, adecuación y eficacia del SGC considerando los resultados del análisis y evaluación y las salidas de la revisión por la dirección?",
    ]),
]

# ---------------------------------------------------------------------------
# ISO 14001:2015
# ---------------------------------------------------------------------------
_ISO14001 = [
    ("4.1", "Comprensión de la organización y de su contexto", [
        "¿Se han determinado las cuestiones externas e internas que afectan la capacidad de lograr los resultados previstos del SGA, incluidas las condiciones ambientales que afectan o pueden verse afectadas por la organización (clima, calidad del aire y del agua, uso del suelo, disponibilidad de recursos naturales, biodiversidad)?",
        "¿Se revisan periódicamente estas cuestiones y se consideran como insumo para la planificación ambiental?",
    ]),
    ("4.2", "Comprensión de las necesidades y expectativas de las partes interesadas", [
        "¿Se han identificado las partes interesadas pertinentes al SGA (comunidades vecinas, autoridades ambientales como OEFA, ANA o el gobierno local, ONG, clientes) y sus necesidades y expectativas?",
        "¿Se ha determinado cuáles de esas necesidades y expectativas se convierten en requisitos legales y otros requisitos que la organización suscribe?",
    ]),
    ("4.3", "Determinación del alcance del sistema de gestión ambiental", [
        "¿El alcance del SGA está documentado considerando los límites físicos y organizacionales, las actividades, productos y servicios, y la autoridad y capacidad para ejercer control e influencia?",
        "¿Se han incluido en el alcance todas las actividades, productos y servicios con aspectos ambientales significativos, sin exclusiones injustificadas?",
    ]),
    ("4.4", "Sistema de gestión ambiental", [
        "¿Se ha establecido, implementado y mantenido el SGA, incluidos los procesos necesarios y sus interacciones, para lograr los resultados previstos, incluida la mejora del desempeño ambiental?",
    ]),
    ("5.1", "Liderazgo y compromiso", [
        "¿La alta dirección asume la rendición de cuentas de la eficacia del SGA y asegura que la política y los objetivos ambientales sean compatibles con la dirección estratégica y el contexto?",
        "¿La alta dirección asegura la integración de los requisitos del SGA en los procesos de negocio y la disponibilidad de los recursos necesarios para la gestión ambiental?",
        "¿La alta dirección comunica la importancia de una gestión ambiental eficaz y apoya a otros roles pertinentes para demostrar liderazgo ambiental en sus áreas?",
    ]),
    ("5.2", "Política ambiental", [
        "¿La política ambiental incluye compromisos explícitos de protección del medio ambiente (incluida la prevención de la contaminación), de cumplimiento de los requisitos legales y otros requisitos, y de mejora continua del SGA para mejorar el desempeño ambiental?",
        "¿La política es apropiada a la naturaleza, magnitud e impactos ambientales de sus actividades, está documentada, se comunica internamente y está disponible para las partes interesadas?",
    ]),
    ("5.3", "Roles, responsabilidades y autoridades en la organización", [
        "¿Se han asignado y comunicado responsabilidades y autoridades ambientales, incluida la de asegurar la conformidad del SGA con la ISO 14001 e informar a la alta dirección sobre el desempeño del SGA y el desempeño ambiental?",
    ]),
    ("6.1.1", "Acciones para abordar riesgos y oportunidades – Generalidades", [
        "¿Se han determinado los riesgos y oportunidades relacionados con los aspectos ambientales, los requisitos legales y otros requisitos, y las cuestiones y requisitos identificados en 4.1 y 4.2?",
        "¿Se han determinado las situaciones de emergencia potenciales dentro del alcance del SGA, incluidas las que pueden tener impacto ambiental (derrames, incendios, fugas de sustancias)?",
    ]),
    ("6.1.2", "Aspectos ambientales", [
        "¿Se han identificado los aspectos ambientales de las actividades, productos y servicios que la organización puede controlar y en los que puede influir, y sus impactos ambientales asociados, desde una perspectiva de ciclo de vida?",
        "¿La identificación considera condiciones normales, anormales y situaciones de emergencia razonablemente previsibles, así como cambios planificados, nuevos desarrollos y actividades nuevas o modificadas?",
        "¿Se han determinado los aspectos ambientales significativos mediante criterios establecidos (p. ej., matriz de identificación y evaluación de aspectos e impactos) y se comunican entre los diferentes niveles y funciones?",
    ]),
    ("6.1.3", "Requisitos legales y otros requisitos", [
        "¿Se han determinado y se tiene acceso a los requisitos legales ambientales aplicables a los aspectos ambientales (p. ej., Ley General del Ambiente, ECA, LMP, normativa de residuos sólidos y sectorial) y a otros requisitos que la organización suscribe?",
        "¿Se ha determinado cómo se aplican estos requisitos a la organización y se mantiene información documentada actualizada (matriz de requisitos legales ambientales)?",
    ]),
    ("6.1.4", "Planificación de acciones", [
        "¿Se han planificado acciones para abordar los aspectos ambientales significativos, los requisitos legales y otros requisitos y los riesgos y oportunidades, integrándolas en los procesos del SGA o de negocio?",
        "¿Al planificar estas acciones se consideran las opciones tecnológicas y los requisitos financieros, operacionales y de negocio, y se ha definido cómo evaluar su eficacia?",
    ]),
    ("6.2.1", "Objetivos ambientales", [
        "¿Se han establecido objetivos ambientales para las funciones y niveles pertinentes, considerando los aspectos ambientales significativos y los requisitos legales, coherentes con la política ambiental y medibles (p. ej., reducción del consumo de agua, energía o de la generación de residuos)?",
        "¿Los objetivos ambientales son objeto de seguimiento, se comunican y se actualizan según corresponda?",
    ]),
    ("6.2.2", "Planificación de acciones para lograr los objetivos ambientales", [
        "¿Se ha determinado qué se hará, qué recursos se requerirán, quién será responsable, cuándo se finalizará y cómo se evaluarán los resultados, incluidos los indicadores de seguimiento del avance hacia los objetivos ambientales?",
        "¿Se ha considerado cómo se integrarán las acciones para lograr los objetivos ambientales en los procesos de negocio de la organización?",
    ]),
    ("7.1", "Recursos", [
        "¿Se han determinado y proporcionado los recursos humanos, financieros, tecnológicos y de infraestructura necesarios para el establecimiento, implementación, mantenimiento y mejora continua del SGA?",
    ]),
    ("7.2", "Competencia", [
        "¿Se ha determinado la competencia necesaria de las personas cuyo trabajo afecta el desempeño ambiental y la capacidad de cumplir los requisitos legales y otros requisitos?",
        "¿Se han determinado las necesidades de formación asociadas a los aspectos ambientales y al SGA, se toman acciones para cubrirlas y se conservan registros de competencia?",
    ]),
    ("7.3", "Toma de conciencia", [
        "¿El personal es consciente de la política ambiental, de los aspectos ambientales significativos e impactos reales o potenciales relacionados con su trabajo, de su contribución a la eficacia del SGA y de las implicaciones de no cumplir los requisitos, incluidos los legales?",
    ]),
    ("7.4.1", "Comunicación – Generalidades", [
        "¿Se han establecido procesos de comunicación interna y externa pertinentes al SGA (qué, cuándo, a quién y cómo), considerando los requisitos legales y asegurando que la información ambiental comunicada sea coherente y fiable?",
    ]),
    ("7.4.2", "Comunicación interna", [
        "¿Se comunica internamente la información pertinente del SGA entre los diversos niveles y funciones, incluidos sus cambios, y los procesos de comunicación permiten que las personas contribuyan a la mejora continua?",
    ]),
    ("7.4.3", "Comunicación externa", [
        "¿Se comunica externamente la información pertinente al SGA según los procesos establecidos y lo exigido por los requisitos legales (reportes a la autoridad, informes de monitoreo ambiental, atención de quejas o denuncias ambientales)?",
    ]),
    ("7.5.1", "Información documentada – Generalidades", [
        "¿El SGA incluye la información documentada requerida por la ISO 14001 (alcance, política, riesgos y oportunidades, aspectos significativos, requisitos legales, objetivos, controles operacionales, emergencias, resultados de seguimiento y evaluación del cumplimiento) y la que la organización determina necesaria?",
    ]),
    ("7.5.2", "Creación y actualización", [
        "¿Los documentos y registros ambientales se identifican, describen, revisan y aprueban adecuadamente, con el formato y medio apropiados?",
    ]),
    ("7.5.3", "Control de la información documentada", [
        "¿La información documentada del SGA, incluida la de origen externo (permisos, licencias, certificaciones e instrumentos de gestión ambiental), se controla en cuanto a disponibilidad, protección, distribución, acceso, versiones, conservación y disposición?",
    ]),
    ("8.1", "Planificación y control operacional", [
        "¿Se han establecido criterios de operación y controles para los procesos asociados a aspectos ambientales significativos (manejo de residuos sólidos y peligrosos, efluentes, emisiones, ruido, almacenamiento de sustancias químicas)?",
        "¿Se controlan los cambios planificados, se revisan las consecuencias de los cambios no previstos y se controlan o influencian los procesos contratados externamente?",
        "Desde la perspectiva del ciclo de vida, ¿se consideran requisitos ambientales en el diseño y desarrollo y en la compra de productos y servicios, se comunican requisitos a proveedores y contratistas, y se informa sobre los impactos potenciales en el transporte, uso, tratamiento al fin de la vida útil y disposición final?",
    ]),
    ("8.2", "Preparación y respuesta ante emergencias", [
        "¿Se han establecido procesos para prepararse y responder a situaciones de emergencia ambiental potenciales (planes de contingencia ante derrames, incendios o fugas, kits antiderrames) para prevenir o mitigar impactos ambientales adversos?",
        "¿Se ponen a prueba periódicamente las acciones de respuesta planificadas (simulacros ambientales) y se revisan los procesos después de las pruebas o de la ocurrencia de emergencias?",
        "¿Se proporciona información y formación sobre preparación y respuesta ante emergencias a las partes interesadas pertinentes, incluido el personal y los contratistas?",
    ]),
    ("9.1.1", "Seguimiento, medición, análisis y evaluación – Generalidades", [
        "¿Se ha determinado qué necesita seguimiento y medición del desempeño ambiental (consumos de agua y energía, generación de residuos, emisiones, vertimientos), los métodos, los criterios y los indicadores?",
        "¿Los equipos de seguimiento y medición ambiental están calibrados o verificados y los monitoreos se realizan con laboratorios acreditados cuando corresponde?",
        "¿Se evalúa el desempeño ambiental y la eficacia del SGA, y se comunica la información pertinente interna y externamente según los procesos de comunicación establecidos?",
    ]),
    ("9.1.2", "Evaluación del cumplimiento", [
        "¿Se evalúa periódicamente, con una frecuencia definida, el cumplimiento de los requisitos legales y otros requisitos, y se toman acciones cuando es necesario?",
        "¿Se mantiene el conocimiento y la comprensión del estado de cumplimiento y se conserva información documentada de los resultados de la evaluación?",
    ]),
    ("9.2.1", "Auditoría interna – Generalidades", [
        "¿Se llevan a cabo auditorías internas a intervalos planificados para determinar si el SGA es conforme con los requisitos de la organización y de la ISO 14001, y si se implementa y mantiene eficazmente?",
    ]),
    ("9.2.2", "Programa de auditoría interna", [
        "¿El programa de auditoría interna considera la importancia ambiental de los procesos involucrados, los cambios que afectan a la organización y los resultados de las auditorías previas?",
        "¿Se definen los criterios y el alcance de cada auditoría, se selecciona a auditores objetivos e imparciales, se informan los resultados a la dirección pertinente y se conservan registros?",
    ]),
    ("9.3", "Revisión por la dirección", [
        "¿La revisión por la dirección considera los cambios en los aspectos ambientales significativos, los requisitos legales, los riesgos y oportunidades, el grado de logro de los objetivos ambientales, el desempeño ambiental (incluido el cumplimiento legal) y las comunicaciones de las partes interesadas, incluidas las quejas?",
        "¿Las salidas de la revisión incluyen conclusiones sobre la conveniencia, adecuación y eficacia del SGA, decisiones de mejora, cambios, recursos, acciones ante objetivos no logrados y oportunidades de integración con otros procesos de negocio?",
    ]),
    ("10.1", "Mejora – Generalidades", [
        "¿Se determinan oportunidades de mejora e implementan las acciones necesarias para lograr los resultados previstos del SGA?",
    ]),
    ("10.2", "No conformidad y acción correctiva", [
        "Ante una no conformidad ambiental, ¿se toman acciones para controlarla y corregirla y para hacer frente a sus consecuencias, incluida la mitigación de los impactos ambientales adversos?",
        "¿Se analizan las causas, se implementan acciones correctivas apropiadas a la importancia de los impactos ambientales encontrados, se revisa su eficacia y se conserva información documentada?",
    ]),
    ("10.3", "Mejora continua", [
        "¿Se mejora continuamente la conveniencia, adecuación y eficacia del SGA para mejorar el desempeño ambiental, con evidencia de tendencias favorables en los indicadores ambientales?",
    ]),
]

# ---------------------------------------------------------------------------
# ISO 45001:2018
# ---------------------------------------------------------------------------
_ISO45001 = [
    ("4.1", "Comprensión de la organización y de su contexto", [
        "¿Se han determinado las cuestiones externas e internas que afectan la capacidad de lograr los resultados previstos del SGSST (marco legal laboral, cambios tecnológicos, cultura de seguridad, condiciones de trabajo, características de la fuerza laboral)?",
        "¿Se revisan periódicamente estas cuestiones y se consideran en la planificación de la seguridad y salud en el trabajo?",
    ]),
    ("4.2", "Comprensión de las necesidades y expectativas de los trabajadores y de otras partes interesadas", [
        "¿Se han determinado los trabajadores y otras partes interesadas pertinentes al SGSST (trabajadores, contratistas, sindicatos, SUNAFIL, aseguradoras, visitantes) y sus necesidades y expectativas?",
        "¿Se ha determinado cuáles de estas necesidades y expectativas son, o podrían convertirse, en requisitos legales y otros requisitos?",
    ]),
    ("4.3", "Determinación del alcance del sistema de gestión de la SST", [
        "¿El alcance del SGSST está documentado e incluye las actividades, productos y servicios bajo el control o la influencia de la organización que pueden impactar en su desempeño de SST?",
    ]),
    ("4.4", "Sistema de gestión de la SST", [
        "¿Se ha establecido, implementado, mantenido y mejorado continuamente el SGSST, incluidos los procesos necesarios y sus interacciones?",
    ]),
    ("5.1", "Liderazgo y compromiso", [
        "¿La alta dirección asume la responsabilidad y la rendición de cuentas totales de la prevención de lesiones y deterioro de la salud relacionados con el trabajo, y de proporcionar lugares de trabajo y actividades seguros y saludables?",
        "¿La alta dirección desarrolla, lidera y promueve una cultura en la organización que apoye los resultados previstos del SGSST?",
        "¿La alta dirección protege a los trabajadores de represalias al informar incidentes, peligros, riesgos y oportunidades, y apoya el establecimiento y funcionamiento del comité (o supervisor) de seguridad y salud en el trabajo?",
    ]),
    ("5.2", "Política de la SST", [
        "¿La política de SST incluye compromisos de proporcionar condiciones de trabajo seguras y saludables, cumplir los requisitos legales, eliminar los peligros y reducir los riesgos, mejorar continuamente y promover la consulta y participación de los trabajadores?",
        "¿La política está documentada, se comunica a todos los trabajadores, está disponible para las partes interesadas y es apropiada al tamaño, contexto y naturaleza específica de los riesgos para la SST?",
    ]),
    ("5.3", "Roles, responsabilidades y autoridades en la organización", [
        "¿Se han asignado y comunicado responsabilidades y autoridades de SST en todos los niveles, y los trabajadores asumen la responsabilidad sobre los aspectos del SGSST sobre los que tienen control?",
        "¿Se ha asignado la responsabilidad de asegurar la conformidad del SGSST con la ISO 45001 e informar a la alta dirección sobre su desempeño?",
    ]),
    ("5.4", "Consulta y participación de los trabajadores", [
        "¿Se han establecido procesos para la consulta y participación de los trabajadores de todos los niveles (y de sus representantes, cuando existan) en el desarrollo, planificación, implementación, evaluación y mejora del SGSST?",
        "¿Se proporcionan mecanismos, tiempo, formación y recursos para la participación, y se eliminan obstáculos o barreras (idioma, alfabetización, temor a represalias)?",
        "¿Se enfatiza la consulta a los trabajadores no directivos (necesidades de partes interesadas, política, roles, requisitos legales, objetivos, controles) y su participación en la identificación de peligros, investigación de incidentes y determinación de acciones correctivas?",
    ]),
    ("6.1.1", "Acciones para abordar riesgos y oportunidades – Generalidades", [
        "¿Se han determinado los riesgos y oportunidades que es necesario abordar, considerando el contexto, las partes interesadas, el alcance, los peligros, los riesgos para la SST, los requisitos legales y las situaciones de emergencia potenciales?",
    ]),
    ("6.1.2.1", "Identificación de peligros", [
        "¿Existe un proceso proactivo y continuo de identificación de peligros que considere actividades rutinarias y no rutinarias, factores sociales (carga de trabajo, horarios, acoso), infraestructura, equipos, materiales, condiciones físicas y factores humanos?",
        "¿La identificación de peligros incluye incidentes pasados, situaciones de emergencia potenciales, a todas las personas (trabajadores, contratistas, visitantes) y los cambios reales o propuestos en la organización, operaciones o procesos?",
    ]),
    ("6.1.2.2", "Evaluación de los riesgos para la SST y otros riesgos para el SGSST", [
        "¿Se evalúan los riesgos para la SST a partir de los peligros identificados, considerando la eficacia de los controles existentes (p. ej., matriz IPERC), con una metodología y criterios definidos para que la evaluación sea proactiva y sistemática?",
        "¿Se evalúan otros riesgos relacionados con el establecimiento, implementación, operación y mantenimiento del SGSST?",
    ]),
    ("6.1.2.3", "Evaluación de las oportunidades para la SST y otras oportunidades para el SGSST", [
        "¿Se evalúan las oportunidades para mejorar el desempeño de SST (adaptar el trabajo, la organización y el ambiente a los trabajadores, eliminar peligros) y otras oportunidades para mejorar el SGSST?",
    ]),
    ("6.1.3", "Determinación de los requisitos legales y otros requisitos", [
        "¿Se han determinado y se tiene acceso a los requisitos legales de SST actualizados aplicables a los peligros y riesgos (p. ej., Ley N.° 29783, su reglamento D.S. N.° 005-2012-TR y normas sectoriales) y a otros requisitos?",
        "¿Se ha determinado cómo se aplican y qué necesita comunicarse, y se mantiene información documentada actualizada sobre los requisitos legales y otros requisitos?",
    ]),
    ("6.1.4", "Planificación de acciones", [
        "¿Se han planificado acciones para abordar los riesgos y oportunidades, los requisitos legales y la preparación ante emergencias, considerando la jerarquía de controles y las salidas del SGSST?",
        "¿Se ha planificado cómo integrar e implementar estas acciones en los procesos del SGSST o de negocio y cómo evaluar su eficacia?",
    ]),
    ("6.2.1", "Objetivos de la SST", [
        "¿Se han establecido objetivos de SST medibles en las funciones y niveles pertinentes, coherentes con la política, considerando los resultados de la evaluación de riesgos y la consulta con los trabajadores (p. ej., reducción de los índices de frecuencia y gravedad de accidentes)?",
        "¿Los objetivos de SST son objeto de seguimiento, se comunican y se actualizan según corresponda?",
    ]),
    ("6.2.2", "Planificación para lograr los objetivos de la SST", [
        "¿Se ha determinado qué se hará, qué recursos se requerirán, los responsables, los plazos, cómo se evaluarán los resultados (indicadores) y cómo se integrarán las acciones en los procesos de negocio?",
        "¿Se conserva información documentada sobre los objetivos de SST y los planes para lograrlos (p. ej., programa anual de seguridad y salud en el trabajo)?",
    ]),
    ("7.1", "Recursos", [
        "¿Se han determinado y proporcionado los recursos (humanos, financieros, de infraestructura, tecnológicos y equipos de protección) necesarios para el establecimiento, implementación, mantenimiento y mejora continua del SGSST?",
    ]),
    ("7.2", "Competencia", [
        "¿Se ha determinado la competencia necesaria de los trabajadores que afecta o puede afectar el desempeño de SST, incluida la capacidad de identificar peligros?",
        "¿Los trabajadores reciben la formación adecuada en SST (inducción, capacitación específica por puesto y las capacitaciones mínimas exigidas por la legislación) y se conservan registros como evidencia de la competencia?",
    ]),
    ("7.3", "Toma de conciencia", [
        "¿Los trabajadores son conscientes de la política y los objetivos de SST, de su contribución al SGSST, de los incidentes y resultados de sus investigaciones, de los peligros y riesgos que les conciernen y de su capacidad de alejarse de situaciones de peligro inminente y grave sin sufrir represalias?",
    ]),
    ("7.4.1", "Comunicación – Generalidades", [
        "¿Se han establecido procesos de comunicación interna y externa de SST que determinen qué, cuándo, con quién y cómo comunicar, considerando aspectos de diversidad (género, idioma, cultura, alfabetización, discapacidad)?",
    ]),
    ("7.4.2", "Comunicación interna", [
        "¿Se comunica internamente la información de SST entre los diferentes niveles y funciones, incluidos los cambios en el SGSST, y los procesos de comunicación permiten a los trabajadores contribuir a la mejora continua?",
    ]),
    ("7.4.3", "Comunicación externa", [
        "¿Se comunica externamente la información pertinente de SST según los procesos establecidos y los requisitos legales (notificación de accidentes e incidentes peligrosos a la autoridad, comunicación con contratistas y visitantes)?",
    ]),
    ("7.5.1", "Información documentada – Generalidades", [
        "¿El SGSST incluye la información documentada requerida por la ISO 45001 (política, roles, IPERC, requisitos legales, objetivos, controles operacionales, emergencias, seguimiento, auditorías, incidentes) y la que la organización determina necesaria?",
    ]),
    ("7.5.2", "Creación y actualización", [
        "¿Los documentos de SST (procedimientos, PETS, registros obligatorios) se identifican, describen, revisan y aprueban adecuadamente, con el formato y medio apropiados?",
    ]),
    ("7.5.3", "Control de la información documentada", [
        "¿La información documentada del SGSST está disponible y protegida, incluido el acceso de los trabajadores y sus representantes a la información pertinente, y se conservan los registros obligatorios durante los plazos legales?",
    ]),
    ("8.1.1", "Planificación y control operacional – Generalidades", [
        "¿Se planifican, implementan y controlan los procesos necesarios para cumplir los requisitos del SGSST, estableciendo criterios para los procesos (PETS, permisos de trabajo de alto riesgo, ATS) y controlándolos según dichos criterios?",
        "¿Se adapta el trabajo a los trabajadores y, en lugares de trabajo con múltiples empleadores, se coordinan las partes pertinentes del SGSST con las otras organizaciones?",
    ]),
    ("8.1.2", "Eliminar peligros y reducir riesgos para la SST", [
        "¿Se aplica la jerarquía de controles: eliminación, sustitución, controles de ingeniería, controles administrativos (incluida la formación) y equipos de protección personal?",
        "¿Se verifica la entrega, el uso adecuado, el mantenimiento y la reposición de los equipos de protección personal, con registros?",
    ]),
    ("8.1.3", "Gestión del cambio", [
        "¿Se ha establecido un proceso para la implementación y control de los cambios planificados, temporales y permanentes, que impactan en el desempeño de SST (nuevos productos, procesos, equipos, cambios en las condiciones de trabajo, en los requisitos legales o en los conocimientos sobre peligros)?",
        "¿Se revisan las consecuencias de los cambios no previstos y se toman acciones para mitigar cualquier efecto adverso?",
    ]),
    ("8.1.4.1", "Compras – Generalidades", [
        "¿Se controla la compra de productos y servicios (equipos, sustancias químicas, EPP) para asegurar su conformidad con el SGSST, evaluando sus peligros antes de introducirlos en el lugar de trabajo?",
    ]),
    ("8.1.4.2", "Contratistas", [
        "¿Se coordinan los procesos de compras con los contratistas para identificar peligros y evaluar y controlar los riesgos derivados de sus actividades que impactan en la organización, y viceversa?",
        "¿Se han definido y aplicado criterios de SST para la selección de contratistas y se verifica que sus trabajadores cumplen los requisitos del SGSST (SCTR, capacitación, EPP, aptitud médica)?",
    ]),
    ("8.1.4.3", "Contratación externa", [
        "¿Se asegura que las funciones y procesos contratados externamente están controlados, son coherentes con los requisitos legales y se ha definido el tipo y grado de control a aplicarles dentro del SGSST?",
    ]),
    ("8.2", "Preparación y respuesta ante emergencias", [
        "¿Se ha establecido un plan de respuesta ante emergencias (incendios, sismos, accidentes graves) que incluya la prestación de primeros auxilios, brigadas formadas y equipos de emergencia operativos (extintores, botiquines, señalización, rutas de evacuación)?",
        "¿Se realizan simulacros periódicos, se evalúa la capacidad de respuesta y se revisan los procedimientos después de los simulacros o de emergencias reales?",
        "¿Se comunica y proporciona información pertinente a todos los trabajadores sobre sus deberes y responsabilidades en emergencias, y a contratistas, visitantes, servicios de emergencia y autoridades?",
    ]),
    ("9.1.1", "Seguimiento, medición, análisis y evaluación del desempeño – Generalidades", [
        "¿Se ha determinado qué necesita seguimiento y medición en SST (cumplimiento legal, actividades relacionadas con peligros, progreso de objetivos, eficacia de controles, indicadores de accidentabilidad), los métodos, los criterios y la frecuencia?",
        "¿Se realiza la vigilancia de la salud de los trabajadores (exámenes médicos ocupacionales) y el monitoreo de agentes ocupacionales (ruido, polvo, iluminación, ergonomía) cuando corresponde?",
        "¿Los equipos de seguimiento y medición de SST están calibrados o verificados y se usan y mantienen adecuadamente?",
    ]),
    ("9.1.2", "Evaluación del cumplimiento", [
        "¿Se evalúa con una frecuencia definida el cumplimiento de los requisitos legales y otros requisitos de SST, se toman acciones cuando es necesario y se conserva información documentada de los resultados?",
    ]),
    ("9.2.1", "Auditoría interna – Generalidades", [
        "¿Se llevan a cabo auditorías internas del SGSST a intervalos planificados para determinar si es conforme con los requisitos de la organización y de la ISO 45001, y si se implementa y mantiene eficazmente?",
    ]),
    ("9.2.2", "Programa de auditoría interna", [
        "¿El programa de auditoría considera la importancia de los procesos, los resultados de la evaluación de riesgos y oportunidades y los resultados de auditorías previas, con criterios y alcance definidos y auditores objetivos e imparciales?",
        "¿Los resultados de las auditorías se informan a los directivos pertinentes, a los trabajadores y sus representantes, y se toman acciones para abordar las no conformidades?",
    ]),
    ("9.3", "Revisión por la dirección", [
        "¿La revisión por la dirección considera el estado de las acciones previas, los cambios en el contexto y los requisitos legales, los riesgos y oportunidades, el cumplimiento de la política y los objetivos, los incidentes, las no conformidades, los resultados de seguimiento y auditorías, la consulta y participación de los trabajadores y la adecuación de los recursos?",
        "¿Las salidas de la revisión se comunican a los trabajadores y sus representantes, y se conserva información documentada como evidencia?",
    ]),
    ("10.1", "Mejora – Generalidades", [
        "¿Se determinan oportunidades de mejora e implementan las acciones necesarias para lograr los resultados previstos del SGSST?",
    ]),
    ("10.2", "Incidentes, no conformidades y acciones correctivas", [
        "¿Se ha establecido un proceso para notificar, investigar y tomar acciones ante incidentes (accidentes de trabajo, incidentes peligrosos, enfermedades ocupacionales) y no conformidades, con la participación de los trabajadores?",
        "¿Se analizan las causas raíz, se evalúan los riesgos para la SST antes de tomar acciones, se aplica la jerarquía de controles y se revisa la eficacia de las acciones correctivas?",
        "¿Se conservan registros de la naturaleza de los incidentes y no conformidades, de las acciones tomadas y de su eficacia, y se comunican a los trabajadores pertinentes?",
    ]),
    ("10.3", "Mejora continua", [
        "¿Se mejora continuamente el SGSST promoviendo una cultura que lo apoye y la participación de los trabajadores, comunicando los resultados de la mejora y con evidencia de tendencias favorables en los indicadores de SST?",
    ]),
]


def _build(prefix, rows):
    subs = []
    for code, title, questions in rows:
        subs.append({
            "code": code,
            "title": title,
            "clause": code.split(".")[0],
            "questions": [
                {"id": f"{prefix}|{code}|{i}", "num": f"{code}-P{i}", "texto": q,
                 "code": code, "clause": code.split(".")[0], "std": prefix}
                for i, q in enumerate(questions, start=1)
            ],
        })
    return subs


STANDARDS = {
    "ISO9001": {
        "id": "ISO9001",
        "nombre": "ISO 9001:2015",
        "corto": "ISO 9001",
        "titulo": "Sistema de Gestión de la Calidad",
        "sigla": "SGC",
        "color": "#1d4ed8",
        "color_suave": "#dbeafe",
        "icono": "🏅",
        "descripcion": "Evalúa la capacidad de la organización para proporcionar regularmente productos y servicios que satisfagan los requisitos del cliente y los legales, y aumentar la satisfacción del cliente.",
        "subclausulas": _build("ISO9001", _ISO9001),
    },
    "ISO14001": {
        "id": "ISO14001",
        "nombre": "ISO 14001:2015",
        "corto": "ISO 14001",
        "titulo": "Sistema de Gestión Ambiental",
        "sigla": "SGA",
        "color": "#15803d",
        "color_suave": "#dcfce7",
        "icono": "🌿",
        "descripcion": "Evalúa la gestión de los aspectos ambientales, el cumplimiento de los requisitos legales ambientales, la prevención de la contaminación y la mejora del desempeño ambiental.",
        "subclausulas": _build("ISO14001", _ISO14001),
    },
    "ISO45001": {
        "id": "ISO45001",
        "nombre": "ISO 45001:2018",
        "corto": "ISO 45001",
        "titulo": "Sistema de Gestión de Seguridad y Salud en el Trabajo",
        "sigla": "SGSST",
        "color": "#c2410c",
        "color_suave": "#ffedd5",
        "icono": "🦺",
        "descripcion": "Evalúa la prevención de lesiones y deterioro de la salud, la identificación de peligros y evaluación de riesgos, la consulta y participación de los trabajadores y la mejora del desempeño en SST.",
        "subclausulas": _build("ISO45001", _ISO45001),
    },
}

STD_ORDER = ["ISO9001", "ISO14001", "ISO45001"]


def subclauses(std_id, clause=None):
    subs = STANDARDS[std_id]["subclausulas"]
    return [s for s in subs if clause is None or s["clause"] == str(clause)]


def questions(std_id, clause=None, sub_code=None):
    out = []
    for s in subclauses(std_id, clause):
        if sub_code is None or s["code"] == sub_code:
            out.extend(s["questions"])
    return out


QUESTION_INDEX = {q["id"]: q for sid in STD_ORDER for q in questions(sid)}
SUB_INDEX = {(sid, s["code"]): s for sid in STD_ORDER for s in subclauses(sid)}

# ======================================================================
# MODELO Y CÁLCULOS
"""Modelo de datos de la auditoría y cálculos de cumplimiento."""
import copy
import datetime as dt
import uuid
from collections import Counter


# ------------------------------------------------------------------ escalas
SCORES = [0, 20, 40, 60, 80, 100]
SCORE_LABELS = {
    0: "0% – No cumple",
    20: "20% – Cumplimiento muy bajo",
    40: "40% – Cumplimiento bajo",
    60: "60% – Cumplimiento parcial",
    80: "80% – Cumplimiento alto, con algunas deficiencias",
    100: "100% – Cumplimiento total",
}
NA = "NA"
SCORE_OPTIONS = [None] + SCORES + [NA]


def score_label(v):
    if v is None:
        return "— Seleccione el nivel de cumplimiento —"
    if v == NA:
        return "No aplica"
    return SCORE_LABELS.get(v, str(v))


SIN_CLASIFICAR = "— Sin clasificar —"
HALLAZGOS = ["Conformidad", "Observación", "Oportunidad de mejora",
             "No conformidad menor", "No conformidad mayor"]
HALLAZGO_OPTIONS = [SIN_CLASIFICAR] + HALLAZGOS
HALLAZGOS_ACCION = ["No conformidad mayor", "No conformidad menor", "Observación", "Oportunidad de mejora"]
HALLAZGO_COLORS = {
    "Conformidad": "#16a34a",
    "Observación": "#0ea5e9",
    "Oportunidad de mejora": "#8b5cf6",
    "No conformidad menor": "#f59e0b",
    "No conformidad mayor": "#dc2626",
}
HALLAZGO_DEF = {
    "No conformidad mayor": "Incumplimiento de un requisito que afecta la capacidad del sistema de gestión para lograr sus resultados previstos (ausencia total de un requisito, fallo sistémico o riesgo grave).",
    "No conformidad menor": "Incumplimiento puntual o aislado de un requisito que no compromete la capacidad del sistema para lograr sus resultados previstos.",
    "Observación": "Situación que, sin constituir incumplimiento, podría derivar en una no conformidad si no se atiende.",
    "Oportunidad de mejora": "Aspecto que cumple el requisito pero puede optimizarse para mejorar la eficacia o el desempeño.",
    "Conformidad": "El requisito se cumple y está respaldado por evidencia objetiva.",
}

ESTADOS_ACCION = ["Pendiente", "En proceso", "Implementada", "Cerrada (verificada)", "Cancelada"]
VERIFICACION = ["Pendiente de verificación", "Implementada y eficaz", "Implementada, no eficaz", "No implementada"]

# Niveles de interpretación del porcentaje de cumplimiento
LEVELS = [
    (90, "Óptimo", "#15803d"),
    (70, "Bueno", "#65a30d"),
    (50, "Regular", "#f59e0b"),
    (0, "Deficiente", "#dc2626"),
]


def level(p):
    if p is None:
        return "Sin evaluar"
    for th, name, _ in LEVELS:
        if p >= th:
            return name
    return "Deficiente"


def level_color(p):
    if p is None:
        return "#94a3b8"
    for th, _, color in LEVELS:
        if p >= th:
            return color
    return "#dc2626"


# ------------------------------------------------------------------ auditoría
EMPRESA_FIELDS = ["razon_social", "ruc", "representante", "sector", "direccion", "ubicacion",
                  "trabajadores", "telefono", "correo", "responsable_area"]
AUDITOR_FIELDS = ["nombres", "dni", "cargo", "profesion", "especialidad", "correo", "telefono", "tipo"]


def empty_resp():
    return {
        "score": None, "justificacion": "", "justificacion_na": "",
        "evidencia": "", "documentos": "", "codigos": "", "observaciones": "",
        "responsable": "", "hallazgo": SIN_CLASIFICAR, "adjuntos": [],
    }


def new_audit():
    now = dt.datetime.now()
    return {
        "id": None,
        "creado": now.isoformat(timespec="seconds"),
        "actualizado": now.isoformat(timespec="seconds"),
        "empresa": {f: (0 if f == "trabajadores" else "") for f in EMPRESA_FIELDS},
        "auditor": {f: ("Interno" if f == "tipo" else "") for f in AUDITOR_FIELDS},
        "auditoria": {
            "codigo": f"AUD-{now:%Y%m%d-%H%M}",
            "fecha": now.date().isoformat(),
            "tipo": "Interna",
            "normas": [],
            "objetivo": "",
            "alcance": "",
            "procesos": "",
            "responsable": "",
        },
        "respuestas": {},
        "acciones": [],
        "conclusiones": "",
        "recomendaciones": "",
    }


def ensure_schema(audit):
    """Completa claves faltantes (auditorías antiguas o importadas)."""
    base = new_audit()
    for k, v in base.items():
        if k not in audit:
            audit[k] = copy.deepcopy(v)
        elif isinstance(v, dict) and k != "respuestas":
            for kk, vv in v.items():
                audit[k].setdefault(kk, vv)
    for qid, r in list(audit["respuestas"].items()):
        for kk, vv in empty_resp().items():
            r.setdefault(kk, copy.deepcopy(vv))
    for a in audit["acciones"]:
        for kk, vv in empty_action().items():
            a.setdefault(kk, vv)
    return audit


# ------------------------------------------------------------------ estados
def q_state(resp):
    """pendiente | incompleta (falta justificación) | completa"""
    if not resp or resp.get("score") is None:
        return "pendiente"
    s = resp["score"]
    if s == NA:
        return "completa" if str(resp.get("justificacion_na", "")).strip() else "incompleta"
    if s < 100 and not str(resp.get("justificacion", "")).strip():
        return "incompleta"
    return "completa"


def compute(audit, qs):
    r = {"total": len(qs), "respondidas": 0, "completas": 0, "pendientes": 0, "incompletas": 0,
         "na": 0, "aplicables": 0, "evaluadas_aplicables": 0, "suma": 0,
         "conformes": 0, "parciales": 0, "no_conformes": 0, "hallazgos": Counter()}
    for q in qs:
        resp = audit["respuestas"].get(q["id"])
        state = q_state(resp)
        if state == "pendiente":
            r["pendientes"] += 1
        else:
            r["respondidas"] += 1
            if state == "incompleta":
                r["incompletas"] += 1
            else:
                r["completas"] += 1
        if resp and resp.get("hallazgo") in HALLAZGOS:
            r["hallazgos"][resp["hallazgo"]] += 1
        s = resp.get("score") if resp else None
        if s == NA:
            r["na"] += 1
            continue
        r["aplicables"] += 1
        if s is None:
            continue
        r["evaluadas_aplicables"] += 1
        r["suma"] += s
        if s == 100:
            r["conformes"] += 1
        elif s == 0:
            r["no_conformes"] += 1
        else:
            r["parciales"] += 1
    # Fórmula: (Σ % obtenidos / (N.º preguntas aplicables × 100)) × 100
    # Se calcula sobre las preguntas aplicables ya evaluadas; las pendientes se
    # reflejan en el avance y en el estado de evaluación.
    r["pct"] = (r["suma"] / (r["evaluadas_aplicables"] * 100) * 100) if r["evaluadas_aplicables"] else None
    r["avance"] = (r["completas"] / r["total"] * 100) if r["total"] else 0
    if r["respondidas"] == 0:
        r["estado"] = "Sin iniciar"
    elif r["completas"] == r["total"]:
        r["estado"] = "Evaluada"
    else:
        r["estado"] = "En proceso"
    r["hallazgos_total"] = sum(v for k, v in r["hallazgos"].items() if k != "Conformidad")
    return r


def std_summary(audit, std_id):
    overall = compute(audit, questions(std_id))
    clauses = []
    for c, name in CLAUSES.items():
        st = compute(audit, questions(std_id, c))
        st.update({"clause": c, "name": name})
        clauses.append(st)
    subs = []
    for s in subclauses(std_id):
        st = compute(audit, s["questions"])
        st.update({"code": s["code"], "title": s["title"], "clause": s["clause"]})
        subs.append(st)
    return {"overall": overall, "clauses": clauses, "subs": subs}


def audit_resumen(audit):
    """Resumen compacto para el historial: {std: pct}"""
    out = {}
    for sid in STD_ORDER:
        o = compute(audit, questions(sid))
        if o["respondidas"] > 0 or sid in audit["auditoria"].get("normas", []):
            out[sid] = {"pct": o["pct"], "avance": o["avance"], "estado": o["estado"],
                        "clauses": {c: compute(audit, questions(sid, c))["pct"] for c in CLAUSES}}
    return out


def evaluated_standards(audit):
    sel = list(audit["auditoria"].get("normas", []))
    for sid in STD_ORDER:
        if sid not in sel and compute(audit, questions(sid))["respondidas"] > 0:
            sel.append(sid)
    return [s for s in STD_ORDER if s in sel]


def findings(audit, std_ids=None, include_conformidad=False):
    out = []
    for qid, resp in audit["respuestas"].items():
        q = QUESTION_INDEX.get(qid)
        if not q or (std_ids and q["std"] not in std_ids):
            continue
        h = resp.get("hallazgo")
        if h in HALLAZGOS and (include_conformidad or h != "Conformidad"):
            out.append({"qid": qid, "std": q["std"], "code": q["code"], "num": q["num"],
                        "pregunta": q["texto"], "hallazgo": h, "score": resp.get("score"),
                        "justificacion": resp.get("justificacion") or resp.get("justificacion_na", ""),
                        "evidencia": resp.get("evidencia", ""), "responsable": resp.get("responsable", "")})
    order = {h: i for i, h in enumerate(HALLAZGOS_ACCION + ["Conformidad"])}
    out.sort(key=lambda f: (order.get(f["hallazgo"], 9), STD_ORDER.index(f["std"]), _code_key(f["code"])))
    return out


def _code_key(code):
    return [int(x) for x in code.split(".")]


# ------------------------------------------------------------------ acciones
def empty_action():
    return {
        "id": uuid.uuid4().hex[:8], "origen": "", "descripcion": "", "norma": "", "clausula": "",
        "tipo": "No conformidad menor", "causa": "", "accion": "", "responsable": "",
        "fecha_inicio": None, "fecha_limite": None, "estado": "Pendiente",
        "evidencia_cierre": "", "fecha_verificacion": None, "verificacion": "Pendiente de verificación",
    }


def import_findings(audit):
    existing = {a.get("origen") for a in audit["acciones"]}
    n = 0
    for f in findings(audit):
        if f["hallazgo"] not in HALLAZGOS_ACCION or f["qid"] in existing:
            continue
        a = empty_action()
        desc = f["pregunta"]
        if f["justificacion"]:
            desc = f"{f['justificacion']} (Requisito evaluado: {f['pregunta']})"
        a.update({"origen": f["qid"], "descripcion": desc, "norma": STANDARDS[f["std"]]["nombre"],
                  "clausula": f["code"], "tipo": f["hallazgo"], "responsable": f["responsable"]})
        audit["acciones"].append(a)
        n += 1
    return n


def _to_date(v):
    if not v:
        return None
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


def action_overdue(a, today=None):
    today = today or dt.date.today()
    lim = _to_date(a.get("fecha_limite"))
    return bool(lim and lim < today and a.get("estado") not in ("Implementada", "Cerrada (verificada)", "Cancelada"))


def action_stats(audit):
    acts = audit["acciones"]
    c = Counter(a.get("estado") for a in acts)
    total = len([a for a in acts if a.get("estado") != "Cancelada"])
    cerradas = c.get("Cerrada (verificada)", 0)
    implementadas = c.get("Implementada", 0) + cerradas
    return {
        "total": total, "pendientes": c.get("Pendiente", 0), "proceso": c.get("En proceso", 0),
        "implementadas": implementadas, "cerradas": cerradas,
        "vencidas": sum(action_overdue(a) for a in acts),
        "eficaces": sum(1 for a in acts if a.get("verificacion") == "Implementada y eficaz"),
        "avance": (implementadas / total * 100) if total else 0,
    }


# ------------------------------------------------------------------ textos automáticos
def auto_conclusions(audit):
    lines = []
    emp = audit["empresa"].get("razon_social") or "la organización"
    for sid in evaluated_standards(audit):
        S = std_summary(audit, sid)
        o = S["overall"]
        if o["pct"] is None:
            continue
        cl = [c for c in S["clauses"] if c["pct"] is not None]
        best = max(cl, key=lambda c: c["pct"]) if cl else None
        worst = min(cl, key=lambda c: c["pct"]) if cl else None
        txt = (f"• {STANDARDS[sid]['nombre']} ({STANDARDS[sid]['titulo']}): {emp} alcanza un "
               f"{o['pct']:.1f}% de cumplimiento, nivel «{level(o['pct'])}». ")
        if best and worst and best is not worst:
            txt += (f"La cláusula con mejor desempeño es la {best['clause']} – {best['name']} ({best['pct']:.1f}%) "
                    f"y la que requiere mayor atención es la {worst['clause']} – {worst['name']} ({worst['pct']:.1f}%). ")
        h = o["hallazgos"]
        txt += (f"Se identificaron {h.get('No conformidad mayor', 0)} no conformidad(es) mayor(es), "
                f"{h.get('No conformidad menor', 0)} menor(es), {h.get('Observación', 0)} observación(es) y "
                f"{h.get('Oportunidad de mejora', 0)} oportunidad(es) de mejora.")
        if o["pendientes"] or o["incompletas"]:
            txt += f" La evaluación no está concluida: quedan {o['pendientes'] + o['incompletas']} pregunta(s) pendiente(s) o sin justificar."
        lines.append(txt)
    if not lines:
        return "Aún no se registran evaluaciones suficientes para generar conclusiones."
    return "\n".join(lines)


def auto_recommendations(audit):
    recs = []
    for sid in evaluated_standards(audit):
        S = std_summary(audit, sid)
        low = [c for c in S["clauses"] if c["pct"] is not None and c["pct"] < 70]
        for c in sorted(low, key=lambda c: c["pct"]):
            recs.append(f"• {STANDARDS[sid]['corto']} – Priorizar el fortalecimiento de la cláusula {c['clause']} "
                        f"({c['name']}, {c['pct']:.1f}%), atendiendo las justificaciones registradas en el checklist.")
    if any(f["hallazgo"] in ("No conformidad mayor", "No conformidad menor") for f in findings(audit)):
        recs.append("• Implementar las acciones correctivas del plan de acción dentro de los plazos establecidos, "
                    "analizando la causa raíz de cada no conformidad y verificando su eficacia.")
    recs.append("• Programar una auditoría de seguimiento para verificar el cierre de los hallazgos y la evolución del cumplimiento.")
    return "\n".join(recs)

# ======================================================================
# ALMACENAMIENTO
"""Persistencia de auditorías en SQLite (archivo local) + respaldo JSON."""
import json
import os
import sqlite3
import datetime as dt
from pathlib import Path


DB_PATH = Path(os.environ.get("AUDIT_DB_PATH",
                              Path(__file__).resolve().parent / "data" / "auditorias.db"))


def _conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.execute("""CREATE TABLE IF NOT EXISTS auditorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT, empresa TEXT, fecha TEXT, tipo TEXT, auditor TEXT,
        normas TEXT, resumen TEXT, creado TEXT, actualizado TEXT, data TEXT)""")
    return c


def save_audit(audit):
    audit["actualizado"] = dt.datetime.now().isoformat(timespec="seconds")
    resumen = M.audit_resumen(audit)
    row = (audit["auditoria"].get("codigo", ""), audit["empresa"].get("razon_social", ""),
           audit["auditoria"].get("fecha", ""), audit["auditoria"].get("tipo", ""),
           audit["auditor"].get("nombres", ""), json.dumps(M.evaluated_standards(audit)),
           json.dumps(resumen), audit.get("creado", ""), audit["actualizado"])
    with _conn() as c:
        if audit.get("id"):
            cur = c.execute("SELECT id FROM auditorias WHERE id=?", (audit["id"],)).fetchone()
            if cur:
                c.execute("""UPDATE auditorias SET codigo=?, empresa=?, fecha=?, tipo=?, auditor=?, normas=?,
                             resumen=?, creado=?, actualizado=?, data=? WHERE id=?""",
                          row + (json.dumps(audit, ensure_ascii=False), audit["id"]))
                return audit["id"]
        cur = c.execute("""INSERT INTO auditorias (codigo, empresa, fecha, tipo, auditor, normas, resumen,
                           creado, actualizado, data) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                        row + ("{}",))
        audit["id"] = cur.lastrowid
        c.execute("UPDATE auditorias SET data=? WHERE id=?", (json.dumps(audit, ensure_ascii=False), audit["id"]))
        return audit["id"]


def list_audits():
    with _conn() as c:
        rows = c.execute("""SELECT id, codigo, empresa, fecha, tipo, auditor, normas, resumen, actualizado
                            FROM auditorias ORDER BY fecha DESC, id DESC""").fetchall()
    out = []
    for r in rows:
        out.append({"id": r[0], "codigo": r[1], "empresa": r[2], "fecha": r[3], "tipo": r[4],
                    "auditor": r[5], "normas": json.loads(r[6] or "[]"),
                    "resumen": json.loads(r[7] or "{}"), "actualizado": r[8]})
    return out


def load_audit(audit_id):
    with _conn() as c:
        r = c.execute("SELECT data FROM auditorias WHERE id=?", (audit_id,)).fetchone()
    if not r:
        return None
    audit = json.loads(r[0])
    audit["id"] = audit_id
    return M.ensure_schema(audit)


def delete_audit(audit_id):
    with _conn() as c:
        c.execute("DELETE FROM auditorias WHERE id=?", (audit_id,))


def export_all():
    with _conn() as c:
        rows = c.execute("SELECT data FROM auditorias ORDER BY id").fetchall()
    return json.dumps({"app": "SIG-Auditoria-ISO", "version": 1,
                       "exportado": dt.datetime.now().isoformat(timespec="seconds"),
                       "auditorias": [json.loads(r[0]) for r in rows]}, ensure_ascii=False, indent=1)


def import_json(text):
    """Importa un respaldo completo o una auditoría individual. Devuelve n.º importadas."""
    data = json.loads(text)
    audits = data.get("auditorias") if isinstance(data, dict) and "auditorias" in data else [data]
    n = 0
    for a in audits:
        if not isinstance(a, dict) or "respuestas" not in a:
            continue
        a = M.ensure_schema(a)
        a["id"] = None  # se crea como nuevo registro
        save_audit(a)
        n += 1
    return n

# ======================================================================
# INFORMES PDF Y EXCEL
"""Generación del informe de auditoría en PDF (ReportLab) y exportación a Excel (openpyxl)."""
import base64
import datetime as dt
import io
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # noqa: E402
from reportlab.lib.units import cm  # noqa: E402
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,  # noqa: E402
                                Spacer, Table, TableStyle)

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402


NAVY = colors.HexColor("#0f2a4a")
SLATE = colors.HexColor("#475569")
LIGHT = colors.HexColor("#f1f5f9")
GRID = colors.HexColor("#cbd5e1")


def _p(text, style):
    text = "" if text is None else str(text)
    return Paragraph(escape(text).replace("\n", "<br/>"), style)


def _fmt_pct(v):
    return "—" if v is None else f"{v:.1f}%"


def _fmt_score(v):
    if v is None:
        return "Pendiente"
    if v == M.NA:
        return "No aplica"
    return f"{v}%"


def _fmt_date(v):
    if not v:
        return "—"
    try:
        return dt.date.fromisoformat(str(v)[:10]).strftime("%d/%m/%Y")
    except ValueError:
        return str(v)


# ====================================================================== PDF
def _styles():
    ss = getSampleStyleSheet()
    base = ParagraphStyle("base", parent=ss["Normal"], fontName="Helvetica", fontSize=9.5, leading=13,
                          alignment=TA_JUSTIFY, textColor=colors.HexColor("#0f172a"))
    return {
        "base": base,
        "small": ParagraphStyle("small", parent=base, fontSize=8, leading=10.5, alignment=0),
        "cell": ParagraphStyle("cell", parent=base, fontSize=8, leading=10, alignment=0),
        "cellb": ParagraphStyle("cellb", parent=base, fontSize=8, leading=10, alignment=0, fontName="Helvetica-Bold"),
        "head": ParagraphStyle("head", parent=base, fontSize=8, leading=10, alignment=0,
                               fontName="Helvetica-Bold", textColor=colors.white),
        "h1": ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=14, leading=18,
                             textColor=NAVY, spaceBefore=6, spaceAfter=8, alignment=0),
        "h2": ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                             textColor=NAVY, spaceBefore=8, spaceAfter=5, alignment=0),
        "h3": ParagraphStyle("h3", parent=base, fontName="Helvetica-Bold", fontSize=10, leading=13,
                             textColor=SLATE, spaceBefore=6, spaceAfter=3, alignment=0),
        "cover_t": ParagraphStyle("cover_t", parent=base, fontName="Helvetica-Bold", fontSize=24, leading=30,
                                  alignment=TA_CENTER, textColor=NAVY),
        "cover_s": ParagraphStyle("cover_s", parent=base, fontSize=12.5, leading=17, alignment=TA_CENTER,
                                  textColor=SLATE),
        "center": ParagraphStyle("center", parent=base, alignment=TA_CENTER),
    }


def _table(data, widths, header=True, zebra=True, font=8):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), font),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
               ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    if zebra:
        for i in range(1 if header else 0, len(data)):
            if i % 2 == 0:
                st.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(st))
    return t


def _kv_table(rows, S, w=(5.2 * cm, 11.8 * cm)):
    data = [[_p(k, S["cellb"]), _p(v if v not in (None, "") else "—", S["cell"])] for k, v in rows]
    t = Table(data, colWidths=w)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, GRID), ("BACKGROUND", (0, 0), (0, -1), LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def _bar_chart_png(labels, values, title, color_fn=level_color, w=7.2, h=3.0):
    fig, ax = plt.subplots(figsize=(w, h), dpi=160)
    vals = [v if v is not None else 0 for v in values]
    bars = ax.bar(labels, vals, color=[color_fn(v) for v in values], width=0.6, edgecolor="none")
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, (v or 0) + 2, "—" if v is None else f"{v:.0f}%",
                ha="center", va="bottom", fontsize=8, color="#0f172a")
    ax.set_ylim(0, 110)
    ax.set_ylabel("% de cumplimiento", fontsize=8)
    ax.set_title(title, fontsize=10, color="#0f2a4a", loc="left", fontweight="bold")
    ax.tick_params(labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.grid(True, color="#e2e8f0", linewidth=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf


def _on_page(audit):
    emp = audit["empresa"].get("razon_social") or "Organización"
    code = audit["auditoria"].get("codigo", "")

    def draw(canvas, doc):
        canvas.saveState()
        w, h = A4
        if doc.page > 1:
            canvas.setStrokeColor(NAVY)
            canvas.setLineWidth(1.2)
            canvas.line(2 * cm, h - 1.5 * cm, w - 2 * cm, h - 1.5 * cm)
            canvas.setFont("Helvetica-Bold", 8)
            canvas.setFillColor(NAVY)
            canvas.drawString(2 * cm, h - 1.3 * cm, "INFORME DE AUDITORÍA – SISTEMA DE GESTIÓN")
            canvas.setFont("Helvetica", 8)
            canvas.drawRightString(w - 2 * cm, h - 1.3 * cm, f"{emp[:60]}  |  {code}")
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(SLATE)
        canvas.drawString(2 * cm, 1.2 * cm, f"Generado el {dt.datetime.now():%d/%m/%Y %H:%M}")
        canvas.drawRightString(w - 2 * cm, 1.2 * cm, f"Página {doc.page}")
        canvas.restoreState()
    return draw


def build_pdf(audit, std_ids=None):
    std_ids = std_ids or M.evaluated_standards(audit)
    S = _styles()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2.1 * cm, bottomMargin=2 * cm,
                            title=f"Informe de auditoría {audit['auditoria'].get('codigo', '')}",
                            author=audit["auditor"].get("nombres", ""))
    E, A, AU = audit["empresa"], audit["auditoria"], audit["auditor"]
    story = []
    W = 17 * cm

    # ---------------- Portada
    band = Table([[_p("INFORME DE AUDITORÍA", ParagraphStyle("b", parent=S["cover_t"], textColor=colors.white))]],
                 colWidths=[W], rowHeights=[2.2 * cm])
    band.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story += [Spacer(1, 2.2 * cm), band, Spacer(1, 0.5 * cm),
              _p("Sistema de Gestión Integrado", S["cover_s"]),
              _p(" · ".join(f"{STANDARDS[s]['nombre']} – {STANDARDS[s]['titulo']}" for s in std_ids) or "—",
                 S["cover_s"]),
              Spacer(1, 1.6 * cm)]
    story.append(_kv_table([
        ("Empresa", E.get("razon_social")), ("RUC", E.get("ruc")),
        ("Representante legal / Gerente", E.get("representante")),
        ("Sector económico", E.get("sector")), ("Dirección fiscal", E.get("direccion")),
        ("Ubicación", E.get("ubicacion")),
        ("Código de auditoría", A.get("codigo")), ("Tipo de auditoría", A.get("tipo")),
        ("Fecha de auditoría", _fmt_date(A.get("fecha"))), ("Auditor", AU.get("nombres")),
    ], S))
    story += [Spacer(1, 2.5 * cm), _p("Documento confidencial – uso exclusivo de la organización auditada", S["center"]),
              PageBreak()]

    # ---------------- 1. Información general
    story.append(_p("1. Información general", S["h1"]))
    story.append(_p("1.1 Datos de la empresa", S["h2"]))
    story.append(_kv_table([
        ("Razón social", E.get("razon_social")), ("RUC", E.get("ruc")),
        ("Representante legal / Gerente general", E.get("representante")),
        ("Sector económico / actividad", E.get("sector")), ("Dirección fiscal", E.get("direccion")),
        ("Ubicación", E.get("ubicacion")), ("N.º de trabajadores", E.get("trabajadores")),
        ("Teléfono", E.get("telefono")), ("Correo institucional", E.get("correo")),
        ("Responsable del área auditada", E.get("responsable_area")),
    ], S))
    story.append(_p("1.2 Información del auditor", S["h2"]))
    story.append(_kv_table([
        ("Nombres y apellidos", AU.get("nombres")), ("DNI", AU.get("dni")), ("Cargo", AU.get("cargo")),
        ("Profesión", AU.get("profesion")), ("Especialidad / formación como auditor", AU.get("especialidad")),
        ("Correo electrónico", AU.get("correo")), ("Teléfono", AU.get("telefono")),
        ("Tipo de auditor", AU.get("tipo")),
    ], S))

    # ---------------- 2. Objetivos y alcance
    story.append(_p("2. Objetivos y alcance de la auditoría", S["h1"]))
    story.append(_kv_table([
        ("Código", A.get("codigo")), ("Fecha", _fmt_date(A.get("fecha"))), ("Tipo de auditoría", A.get("tipo")),
        ("Objetivo", A.get("objetivo")), ("Alcance", A.get("alcance")),
        ("Procesos, actividades o áreas evaluadas", A.get("procesos")),
        ("Responsable del área auditada", A.get("responsable")),
    ], S))

    # ---------------- 3. Normas evaluadas
    story.append(_p("3. Normas evaluadas", S["h1"]))
    rows = [[_p("Norma", S["head"]), _p("Sistema de gestión", S["head"]), _p("N.º de preguntas", S["head"])]]
    for sid in std_ids:
        n = sum(len(s["questions"]) for s in subclauses(sid))
        rows.append([_p(STANDARDS[sid]["nombre"], S["cell"]), _p(STANDARDS[sid]["titulo"], S["cell"]),
                     _p(str(n), S["cell"])])
    story.append(_table(rows, [4 * cm, 10 * cm, 3 * cm]))

    # ---------------- 4. Metodología
    story.append(_p("4. Metodología de evaluación", S["h1"]))
    story.append(_p(
        "La auditoría se realizó mediante listas de verificación estructuradas según las cláusulas 4 a 10 de cada "
        "norma (estructura de alto nivel). Cada pregunta se evaluó con evidencia objetiva obtenida mediante revisión "
        "documental, entrevistas y observación directa, asignando un nivel de cumplimiento según la siguiente escala:",
        S["base"]))
    rows = [[_p("Nivel", S["head"]), _p("Descripción", S["head"])]]
    for v in M.SCORES:
        rows.append([_p(f"{v}%", S["cell"]), _p(M.SCORE_LABELS[v].split("– ", 1)[1], S["cell"])])
    rows.append([_p("N/A", S["cell"]), _p("No aplica (excluida del cálculo, con justificación)", S["cell"])])
    story += [Spacer(1, 4), _table(rows, [3 * cm, 14 * cm])]
    story.append(Spacer(1, 6))
    story.append(_p("El porcentaje de cumplimiento de cada subcláusula, cláusula y norma se calculó con la fórmula:",
                    S["base"]))
    story.append(_p("% de cumplimiento = [ Σ porcentajes obtenidos / (N.º de preguntas aplicables × 100) ] × 100",
                    ParagraphStyle("f", parent=S["center"], fontName="Helvetica-Bold", spaceBefore=4, spaceAfter=4)))
    story.append(_p("Toda puntuación inferior al 100% fue justificada por el auditor. La clasificación de hallazgos es "
                    "independiente del porcentaje de cumplimiento y se basa en los siguientes criterios:", S["base"]))
    rows = [[_p("Tipo de hallazgo", S["head"]), _p("Criterio", S["head"])]]
    for h in ["No conformidad mayor", "No conformidad menor", "Observación", "Oportunidad de mejora", "Conformidad"]:
        rows.append([_p(h, S["cellb"]), _p(M.HALLAZGO_DEF[h], S["cell"])])
    story += [Spacer(1, 4), _table(rows, [4.2 * cm, 12.8 * cm])]
    rows = [[_p("Rango", S["head"]), _p("Interpretación", S["head"])],
            [_p("≥ 90%", S["cell"]), _p("Óptimo", S["cell"])], [_p("70% – 89,9%", S["cell"]), _p("Bueno", S["cell"])],
            [_p("50% – 69,9%", S["cell"]), _p("Regular", S["cell"])], [_p("< 50%", S["cell"]), _p("Deficiente", S["cell"])]]
    story += [Spacer(1, 6), _p("Interpretación del nivel de cumplimiento:", S["base"]), Spacer(1, 3),
              _table(rows, [4.2 * cm, 12.8 * cm])]

    # ---------------- 5. Resultados generales
    story.append(PageBreak())
    story.append(_p("5. Resultados generales", S["h1"]))
    rows = [[_p(h, S["head"]) for h in ["Norma", "% cumpl.", "Nivel", "Avance", "Evaluadas", "Conf.",
                                        "Parc.", "No conf.", "N/A", "Hallazgos"]]]
    summaries = {sid: M.std_summary(audit, sid) for sid in std_ids}
    for sid in std_ids:
        o = summaries[sid]["overall"]
        rows.append([_p(STANDARDS[sid]["corto"], S["cellb"]), _p(_fmt_pct(o["pct"]), S["cell"]),
                     _p(M.level(o["pct"]), S["cell"]), _p(f"{o['avance']:.0f}%", S["cell"]),
                     _p(f"{o['respondidas']}/{o['total']}", S["cell"]), _p(str(o["conformes"]), S["cell"]),
                     _p(str(o["parciales"]), S["cell"]), _p(str(o["no_conformes"]), S["cell"]),
                     _p(str(o["na"]), S["cell"]), _p(str(o["hallazgos_total"]), S["cell"])])
    story.append(_table(rows, [2.3 * cm, 1.7 * cm, 1.9 * cm, 1.5 * cm, 1.8 * cm, 1.3 * cm, 1.3 * cm,
                               1.6 * cm, 1.2 * cm, 2.4 * cm]))
    if std_ids:
        img = _bar_chart_png([STANDARDS[s]["corto"] for s in std_ids],
                             [summaries[s]["overall"]["pct"] for s in std_ids],
                             "Cumplimiento general por norma", w=6.5, h=2.6)
        story += [Spacer(1, 8), Image(img, width=15 * cm, height=6 * cm)]
    pend = [s for s in std_ids if summaries[s]["overall"]["estado"] != "Evaluada"]
    if pend:
        story.append(_p("Nota: las siguientes normas tienen preguntas pendientes o sin justificar, por lo que sus "
                        "resultados son parciales: " + ", ".join(STANDARDS[s]["corto"] for s in pend) + ".",
                        S["small"]))

    # ---------------- 6. Resultados por cláusulas
    story.append(_p("6. Resultados por cláusulas", S["h1"]))
    for sid in std_ids:
        Sm = summaries[sid]
        story.append(_p(f"6.{std_ids.index(sid) + 1} {STANDARDS[sid]['nombre']} – {STANDARDS[sid]['titulo']}", S["h2"]))
        rows = [[_p(h, S["head"]) for h in ["Cláusula", "Denominación", "% cumpl.", "Nivel", "Estado", "Evaluadas"]]]
        for c in Sm["clauses"]:
            rows.append([_p(c["clause"], S["cell"]), _p(c["name"], S["cell"]), _p(_fmt_pct(c["pct"]), S["cell"]),
                         _p(M.level(c["pct"]), S["cell"]), _p(c["estado"], S["cell"]),
                         _p(f"{c['respondidas']}/{c['total']}", S["cell"])])
        story.append(_table(rows, [1.7 * cm, 5.8 * cm, 2 * cm, 2.2 * cm, 2.5 * cm, 2.8 * cm]))
        img = _bar_chart_png([f"C{c['clause']}" for c in Sm["clauses"]], [c["pct"] for c in Sm["clauses"]],
                             f"{STANDARDS[sid]['corto']}: cumplimiento por cláusula")
        story += [Spacer(1, 6), Image(img, width=15.5 * cm, height=6.4 * cm)]
        rows = [[_p(h, S["head"]) for h in ["Subcláusula", "Requisito", "% cumpl.", "Estado"]]]
        for s in Sm["subs"]:
            rows.append([_p(s["code"], S["cell"]), _p(s["title"], S["cell"]), _p(_fmt_pct(s["pct"]), S["cell"]),
                         _p(s["estado"], S["cell"])])
        story += [Spacer(1, 6), _p("Detalle por subcláusula", S["h3"]),
                  _table(rows, [2.2 * cm, 9.6 * cm, 2.2 * cm, 3 * cm])]

    # ---------------- 7. Checklist completo
    story.append(PageBreak())
    story.append(_p("7. Checklist completo con las respuestas", S["h1"]))
    for sid in std_ids:
        story.append(_p(f"{STANDARDS[sid]['nombre']} – {STANDARDS[sid]['titulo']}", S["h2"]))
        for c, cname in CLAUSES.items():
            rows = [[_p(h, S["head"]) for h in ["N.º", "Pregunta de verificación", "Cumpl.", "Hallazgo"]]]
            for s in subclauses(sid, c):
                rows.append([_p(f"{s['code']} {s['title']}", S["cellb"]), "", "", ""])
                for q in s["questions"]:
                    r = audit["respuestas"].get(q["id"], {})
                    h = r.get("hallazgo")
                    rows.append([_p(q["num"], S["cell"]), _p(q["texto"], S["cell"]),
                                 _p(_fmt_score(r.get("score")), S["cell"]),
                                 _p(h if h in M.HALLAZGOS else "—", S["cell"])])
            t = _table(rows, [1.9 * cm, 10.3 * cm, 1.8 * cm, 3 * cm], zebra=False)
            extra = []
            for i, row in enumerate(rows):
                if i > 0 and row[1] == "":
                    extra += [("SPAN", (0, i), (-1, i)), ("BACKGROUND", (0, i), (-1, i), LIGHT)]
            t.setStyle(TableStyle(extra))
            story += [_p(f"Cláusula {c}: {cname}", S["h3"]), t]

    # ---------------- 8. Justificaciones
    story.append(_p("8. Justificaciones de incumplimiento o cumplimiento parcial", S["h1"]))
    rows = [[_p(h, S["head"]) for h in ["N.º", "Norma", "Cumpl.", "Justificación"]]]
    for sid in std_ids:
        for s in subclauses(sid):
            for q in s["questions"]:
                r = audit["respuestas"].get(q["id"])
                if not r or r.get("score") is None or r.get("score") == 100:
                    continue
                just = r.get("justificacion_na") if r["score"] == M.NA else r.get("justificacion")
                rows.append([_p(q["num"], S["cell"]), _p(STANDARDS[sid]["corto"], S["cell"]),
                             _p(_fmt_score(r["score"]), S["cell"]), _p(just or "(sin justificación)", S["cell"])])
    story.append(_table(rows, [1.9 * cm, 1.9 * cm, 1.8 * cm, 11.4 * cm]) if len(rows) > 1
                 else _p("No se registraron requisitos con cumplimiento inferior al 100%.", S["base"]))

    # ---------------- 9. Evidencias
    story.append(_p("9. Evidencias registradas", S["h1"]))
    any_ev = False
    for sid in std_ids:
        for s in subclauses(sid):
            for q in s["questions"]:
                r = audit["respuestas"].get(q["id"])
                if not r:
                    continue
                fields = [("Evidencia objetiva", r.get("evidencia")), ("Documentos revisados", r.get("documentos")),
                          ("Códigos / nombres de documentos", r.get("codigos")),
                          ("Observaciones del auditor", r.get("observaciones")),
                          ("Área / responsable", r.get("responsable"))]
                fields = [(k, v) for k, v in fields if str(v or "").strip()]
                adj = r.get("adjuntos") or []
                if not fields and not adj:
                    continue
                any_ev = True
                block = [_p(f"{q['num']} ({STANDARDS[sid]['corto']}) – {q['texto']}", S["cellb"]), Spacer(1, 2)]
                if adj:
                    fields.append(("Archivos adjuntos", ", ".join(a["name"] for a in adj)))
                if fields:
                    block.append(_kv_table(fields, S, w=(4.6 * cm, 12.4 * cm)))
                imgs = []
                for a in adj:
                    if str(a.get("type", "")).startswith("image/"):
                        try:
                            raw = base64.b64decode(a["data"])
                            im = Image(io.BytesIO(raw))
                            ratio = im.imageHeight / float(im.imageWidth or 1)
                            wpx = 5.2 * cm
                            im.drawWidth, im.drawHeight = wpx, min(wpx * ratio, 6 * cm)
                            imgs.append(im)
                        except Exception:  # imagen dañada o formato no soportado
                            pass
                if imgs:
                    grid = [imgs[i:i + 3] for i in range(0, len(imgs), 3)]
                    grid = [g + [""] * (3 - len(g)) for g in grid]
                    block += [Spacer(1, 3), Table(grid, colWidths=[5.6 * cm] * 3)]
                block.append(Spacer(1, 8))
                story.append(KeepTogether(block) if not imgs else block[0])
                if imgs:
                    story += block[1:]
    if not any_ev:
        story.append(_p("No se registraron evidencias.", S["base"]))

    # ---------------- 10. Hallazgos
    story.append(_p("10. Hallazgos identificados", S["h1"]))
    fl = M.findings(audit, std_ids)
    if fl:
        rows = [[_p(h, S["head"]) for h in ["Tipo", "Norma", "Req.", "Descripción / justificación"]]]
        for f in fl:
            rows.append([_p(f["hallazgo"], S["cellb"]), _p(STANDARDS[f["std"]]["corto"], S["cell"]),
                         _p(f["code"], S["cell"]), _p(f["justificacion"] or f["pregunta"], S["cell"])])
        story.append(_table(rows, [3.3 * cm, 1.9 * cm, 1.6 * cm, 10.2 * cm]))
    else:
        story.append(_p("No se clasificaron hallazgos distintos de conformidad.", S["base"]))

    # ---------------- 11. Plan de acción y recomendaciones
    story.append(_p("11. Plan de acción y recomendaciones", S["h1"]))
    acts = audit.get("acciones", [])
    if acts:
        rows = [[_p(h, S["head"]) for h in ["Hallazgo / req.", "Causa", "Acción correctiva", "Responsable",
                                            "Plazo", "Estado"]]]
        for a in acts:
            rows.append([_p(f"{a.get('tipo', '')} – {a.get('norma', '')} {a.get('clausula', '')}\n{a.get('descripcion', '')}", S["cell"]),
                         _p(a.get("causa") or "—", S["cell"]), _p(a.get("accion") or "—", S["cell"]),
                         _p(a.get("responsable") or "—", S["cell"]),
                         _p(f"{_fmt_date(a.get('fecha_inicio'))} al {_fmt_date(a.get('fecha_limite'))}", S["cell"]),
                         _p(a.get("estado", ""), S["cell"])])
        story.append(_table(rows, [4.6 * cm, 2.6 * cm, 3.6 * cm, 2.2 * cm, 2.2 * cm, 1.8 * cm]))
    else:
        story.append(_p("No se registraron acciones correctivas.", S["base"]))
    story.append(_p("Recomendaciones", S["h2"]))
    story.append(_p(audit.get("recomendaciones") or M.auto_recommendations(audit), S["base"]))

    # ---------------- 12. Conclusiones
    story.append(_p("12. Conclusiones", S["h1"]))
    story.append(_p(audit.get("conclusiones") or M.auto_conclusions(audit), S["base"]))

    # ---------------- 13. Firmas
    sig = Table([
        ["", ""],
        [_p("_______________________________", S["center"]), _p("_______________________________", S["center"])],
        [_p(AU.get("nombres") or "Auditor", ParagraphStyle("sb", parent=S["center"], fontName="Helvetica-Bold")),
         _p(E.get("representante") or "Representante de la empresa",
            ParagraphStyle("sb2", parent=S["center"], fontName="Helvetica-Bold"))],
        [_p(f"Auditor {AU.get('tipo', '').lower()} – DNI {AU.get('dni') or '________'}", S["center"]),
         _p(f"Representante de {E.get('razon_social') or 'la empresa'}", S["center"])],
    ], colWidths=[8.5 * cm, 8.5 * cm], rowHeights=[2.2 * cm, None, None, None])
    story += [Spacer(1, 0.6 * cm), KeepTogether([_p("13. Firmas", S["h1"]), sig])]

    doc.build(story, onFirstPage=_on_page(audit), onLaterPages=_on_page(audit))
    return buf.getvalue()


# ====================================================================== EXCEL
HEAD_FILL = PatternFill("solid", fgColor="0F2A4A")
HEAD_FONT = Font(bold=True, color="FFFFFF")
THIN = Side(style="thin", color="CBD5E1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def _write_table(ws, start_row, headers, rows, widths=None):
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=start_row, column=j, value=h)
        c.fill, c.font, c.alignment, c.border = HEAD_FILL, HEAD_FONT, Alignment(wrap_text=True, vertical="center"), BORDER
    for i, row in enumerate(rows, start=start_row + 1):
        for j, v in enumerate(row, start=1):
            c = ws.cell(row=i, column=j, value=v)
            c.alignment, c.border = WRAP, BORDER
    if widths:
        for j, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(j)].width = w
    return start_row + len(rows) + 1


def _color_pct(ws, col, r0, r1):
    for r in range(r0, r1 + 1):
        c = ws.cell(row=r, column=col)
        if isinstance(c.value, (int, float)):
            c.fill = PatternFill("solid", fgColor=M.level_color(c.value).lstrip("#"))
            c.font = Font(bold=True, color="FFFFFF")
            c.number_format = '0.0"%"'


def build_excel(audit, std_ids=None):
    std_ids = std_ids or M.evaluated_standards(audit)
    wb = Workbook()
    E, A, AU = audit["empresa"], audit["auditoria"], audit["auditor"]

    ws = wb.active
    ws.title = "Datos generales"
    ws["A1"] = "INFORME DE AUDITORÍA – DATOS GENERALES"
    ws["A1"].font = Font(bold=True, size=14, color="0F2A4A")
    rows = [("EMPRESA", ""), ("Razón social", E.get("razon_social")), ("RUC", E.get("ruc")),
            ("Representante legal / Gerente", E.get("representante")), ("Sector económico", E.get("sector")),
            ("Dirección fiscal", E.get("direccion")), ("Ubicación", E.get("ubicacion")),
            ("N.º de trabajadores", E.get("trabajadores")), ("Teléfono", E.get("telefono")),
            ("Correo institucional", E.get("correo")), ("Responsable del área auditada", E.get("responsable_area")),
            ("AUDITOR", ""), ("Nombres y apellidos", AU.get("nombres")), ("DNI", AU.get("dni")),
            ("Cargo", AU.get("cargo")), ("Profesión", AU.get("profesion")), ("Especialidad", AU.get("especialidad")),
            ("Correo", AU.get("correo")), ("Teléfono", AU.get("telefono")), ("Tipo de auditor", AU.get("tipo")),
            ("AUDITORÍA", ""), ("Código", A.get("codigo")), ("Fecha", _fmt_date(A.get("fecha"))),
            ("Tipo", A.get("tipo")), ("Normas", ", ".join(STANDARDS[s]["nombre"] for s in std_ids)),
            ("Objetivo", A.get("objetivo")), ("Alcance", A.get("alcance")), ("Procesos / áreas", A.get("procesos")),
            ("Responsable del área auditada", A.get("responsable"))]
    for i, (k, v) in enumerate(rows, start=3):
        ws.cell(row=i, column=1, value=k).font = Font(bold=True, color="FFFFFF" if v == "" else "0F172A")
        if v == "":
            ws.cell(row=i, column=1).fill = HEAD_FILL
            ws.cell(row=i, column=2).fill = HEAD_FILL
        ws.cell(row=i, column=2, value=v).alignment = WRAP
    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 80

    # Resumen
    ws = wb.create_sheet("Resumen")
    hdr = ["Norma", "Sistema", "% Cumplimiento", "Nivel", "Avance %", "Total preguntas", "Evaluadas",
           "Conformes (100%)", "Parciales (20-80%)", "No conformes (0%)", "No aplica", "NC mayor", "NC menor",
           "Observaciones", "Oport. mejora", "Estado"]
    rows = []
    for sid in std_ids:
        o = M.std_summary(audit, sid)["overall"]
        h = o["hallazgos"]
        rows.append([STANDARDS[sid]["nombre"], STANDARDS[sid]["titulo"],
                     round(o["pct"], 1) if o["pct"] is not None else None, M.level(o["pct"]),
                     round(o["avance"], 1), o["total"], o["respondidas"], o["conformes"], o["parciales"],
                     o["no_conformes"], o["na"], h.get("No conformidad mayor", 0), h.get("No conformidad menor", 0),
                     h.get("Observación", 0), h.get("Oportunidad de mejora", 0), o["estado"]])
    end = _write_table(ws, 1, hdr, rows, [16, 34, 14, 12, 10, 10, 10, 12, 12, 12, 10, 10, 10, 12, 12, 13])
    _color_pct(ws, 3, 2, end - 1)
    ws.freeze_panes = "A2"

    # Cláusulas
    ws = wb.create_sheet("Por cláusula")
    hdr = ["Norma", "Cláusula", "Denominación", "% Cumplimiento", "Nivel", "Estado", "Preguntas", "Evaluadas",
           "Conformes", "Parciales", "No conformes", "No aplica"]
    rows = []
    for sid in std_ids:
        for c in M.std_summary(audit, sid)["clauses"]:
            rows.append([STANDARDS[sid]["corto"], c["clause"], c["name"],
                         round(c["pct"], 1) if c["pct"] is not None else None, M.level(c["pct"]), c["estado"],
                         c["total"], c["respondidas"], c["conformes"], c["parciales"], c["no_conformes"], c["na"]])
    end = _write_table(ws, 1, hdr, rows, [12, 10, 30, 14, 12, 12, 10, 10, 10, 10, 12, 10])
    _color_pct(ws, 4, 2, end - 1)
    ws.freeze_panes = "A2"

    # Subcláusulas
    ws = wb.create_sheet("Por subcláusula")
    hdr = ["Norma", "Cláusula", "Subcláusula", "Requisito", "% Cumplimiento", "Nivel", "Estado"]
    rows = []
    for sid in std_ids:
        for s in M.std_summary(audit, sid)["subs"]:
            rows.append([STANDARDS[sid]["corto"], s["clause"], s["code"], s["title"],
                         round(s["pct"], 1) if s["pct"] is not None else None, M.level(s["pct"]), s["estado"]])
    end = _write_table(ws, 1, hdr, rows, [12, 10, 12, 60, 14, 12, 12])
    _color_pct(ws, 5, 2, end - 1)
    ws.freeze_panes = "A2"

    # Checklists
    for sid in std_ids:
        ws = wb.create_sheet(f"Checklist {STANDARDS[sid]['corto']}"[:31])
        hdr = ["Cláusula", "Subcláusula", "Requisito", "N.º", "Pregunta", "Cumplimiento (%)", "Estado",
               "Justificación", "Evidencia objetiva", "Documentos revisados", "Códigos de documentos",
               "Observaciones", "Área / responsable", "Hallazgo", "Adjuntos"]
        rows = []
        for s in subclauses(sid):
            for q in s["questions"]:
                r = audit["respuestas"].get(q["id"], M.empty_resp())
                sc = r.get("score")
                rows.append([s["clause"], s["code"], s["title"], q["num"], q["texto"],
                             "No aplica" if sc == M.NA else sc, M.q_state(r).capitalize(),
                             r.get("justificacion_na") if sc == M.NA else r.get("justificacion"),
                             r.get("evidencia"), r.get("documentos"), r.get("codigos"), r.get("observaciones"),
                             r.get("responsable"), r.get("hallazgo") if r.get("hallazgo") in M.HALLAZGOS else "",
                             ", ".join(a["name"] for a in r.get("adjuntos") or [])])
        end = _write_table(ws, 1, hdr, rows, [9, 11, 30, 11, 70, 13, 11, 45, 40, 30, 22, 35, 20, 20, 25])
        for rr in range(2, end):
            c = ws.cell(row=rr, column=6)
            if isinstance(c.value, (int, float)):
                c.fill = PatternFill("solid", fgColor=M.level_color(c.value).lstrip("#"))
                c.font = Font(bold=True, color="FFFFFF")
        ws.freeze_panes = "F2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(hdr))}{end - 1}"

    # Hallazgos
    ws = wb.create_sheet("Hallazgos")
    hdr = ["Tipo de hallazgo", "Norma", "Subcláusula", "N.º", "Pregunta", "Cumplimiento", "Justificación",
           "Evidencia", "Responsable"]
    rows = [[f["hallazgo"], STANDARDS[f["std"]]["corto"], f["code"], f["num"], f["pregunta"],
             _fmt_score(f["score"]), f["justificacion"], f["evidencia"], f["responsable"]]
            for f in M.findings(audit, std_ids)]
    end = _write_table(ws, 1, hdr, rows, [22, 11, 12, 12, 60, 13, 45, 40, 20])
    for rr in range(2, end):
        c = ws.cell(row=rr, column=1)
        if c.value in M.HALLAZGO_COLORS:
            c.fill = PatternFill("solid", fgColor=M.HALLAZGO_COLORS[c.value].lstrip("#"))
            c.font = Font(bold=True, color="FFFFFF")
    ws.freeze_panes = "A2"

    # Plan de acción
    ws = wb.create_sheet("Plan de acción")
    hdr = ["ID", "Descripción del hallazgo", "Norma", "Cláusula", "Tipo", "Causa identificada",
           "Acción correctiva", "Responsable", "Fecha inicio", "Fecha límite", "Estado", "¿Vencida?",
           "Evidencia de cierre", "Fecha verificación", "Resultado verificación"]
    rows = [[a.get("id"), a.get("descripcion"), a.get("norma"), a.get("clausula"), a.get("tipo"), a.get("causa"),
             a.get("accion"), a.get("responsable"), _fmt_date(a.get("fecha_inicio")),
             _fmt_date(a.get("fecha_limite")), a.get("estado"), "Sí" if M.action_overdue(a) else "No",
             a.get("evidencia_cierre"), _fmt_date(a.get("fecha_verificacion")), a.get("verificacion")]
            for a in audit.get("acciones", [])]
    _write_table(ws, 1, hdr, rows, [10, 50, 14, 10, 20, 35, 40, 20, 12, 12, 16, 10, 35, 14, 22])
    ws.freeze_panes = "B2"

    # Conclusiones
    ws = wb.create_sheet("Conclusiones")
    ws["A1"], ws["A1"].font = "Conclusiones", Font(bold=True, size=13, color="0F2A4A")
    ws["A2"] = audit.get("conclusiones") or M.auto_conclusions(audit)
    ws["A4"], ws["A4"].font = "Recomendaciones", Font(bold=True, size=13, color="0F2A4A")
    ws["A5"] = audit.get("recomendaciones") or M.auto_recommendations(audit)
    for cell in ("A2", "A5"):
        ws[cell].alignment = WRAP
    ws.column_dimensions["A"].width = 140
    ws.row_dimensions[2].height = 200
    ws.row_dimensions[5].height = 160

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()

# ======================================================================
from types import SimpleNamespace
D = M = R = S = SimpleNamespace(**globals())

ss = st.session_state
MAX_FILE_MB = 5
SHORT = {"4": "Contexto", "5": "Liderazgo", "6": "Planificación", "7": "Apoyo",
         "8": "Operación", "9": "Evaluación", "10": "Mejora"}
PAGES = ["🏠 Panel de control", "🏢 Datos generales", "🧭 Selección de norma", "✅ Checklist",
         "📊 Resultados", "🛠️ Plan de acción", "📄 Informes", "🗂️ Historial"]

# ============================================================== estilos
st.markdown("""
<style>
.block-container {padding-top: 3.2rem; padding-bottom: 3rem; max-width: 1400px;}
h1, h2, h3 {letter-spacing: -0.01em;}
.hero {background: linear-gradient(120deg, #0f2a4a 0%, #1e40af 60%, #0e7490 100%); color: #fff;
       padding: 22px 28px; border-radius: 18px; margin-bottom: 18px; box-shadow: 0 8px 24px rgba(15,42,74,.18);}
.hero h1 {color: #fff; font-size: 1.65rem; margin: 0; padding: 0;}
.hero p {margin: 6px 0 0; color: #dbeafe; font-size: .95rem;}
.kpi {background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 14px 16px;
      box-shadow: 0 1px 3px rgba(15,23,42,.06); height: 100%;}
.kpi-l {font-size: .78rem; color: #64748b; text-transform: uppercase; letter-spacing: .04em; font-weight: 600;}
.kpi-v {font-size: 1.75rem; font-weight: 800; line-height: 1.2; margin-top: 2px;}
.kpi-s {font-size: .78rem; color: #94a3b8;}
.std-card {border-radius: 20px; padding: 24px 22px; color: #fff; min-height: 345px;
           box-shadow: 0 10px 28px rgba(15,23,42,.18); position: relative; overflow: hidden;}
.std-card .ico {font-size: 2.8rem;}
.std-card h3 {color: #fff; margin: 8px 0 2px; font-size: 1.45rem;}
.std-card .sub {font-weight: 600; opacity: .95; font-size: 1rem; margin-bottom: 10px;}
.std-card .desc {font-size: .88rem; opacity: .92; line-height: 1.45;}
.std-card .meta {margin-top: 14px; font-size: .82rem; background: rgba(255,255,255,.16);
                 border-radius: 10px; padding: 8px 12px;}
.cl-card {background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 12px 14px;
          box-shadow: 0 1px 3px rgba(15,23,42,.05); margin-bottom: 6px;}
.cl-card.active {border: 2px solid #1d4ed8; box-shadow: 0 4px 14px rgba(29,78,216,.18);}
.cl-num {font-size: .75rem; font-weight: 700; color: #64748b; text-transform: uppercase;}
.cl-name {font-weight: 700; color: #0f172a; font-size: .95rem; min-height: 2.5em;}
.cl-pct {font-size: 1.5rem; font-weight: 800;}
.bar {background: #e2e8f0; border-radius: 999px; height: 7px; overflow: hidden; margin: 6px 0 6px;}
.bar > div {height: 100%; border-radius: 999px;}
.badge {display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .72rem; font-weight: 700;}
.b-ok {background: #dcfce7; color: #166534;} .b-prog {background: #fef3c7; color: #92400e;}
.b-none {background: #f1f5f9; color: #475569;} .b-err {background: #fee2e2; color: #991b1b;}
.qhead {font-size: .98rem; color: #0f172a; line-height: 1.45;}
.qnum {display: inline-block; background: #0f2a4a; color: #fff; font-weight: 700; font-size: .75rem;
       padding: 2px 8px; border-radius: 6px; margin-right: 6px;}
.section-title {font-size: 1.15rem; font-weight: 800; color: #0f2a4a; margin: 10px 0 6px;}
.step {background: #fff; border: 1px dashed #cbd5e1; border-radius: 12px; padding: 10px 12px; font-size: .85rem;}
.step b {color: #1d4ed8;}
</style>
""", unsafe_allow_html=True)


# ============================================================== estado
def init_state():
    if "audit" not in ss:
        ss.audit = M.new_audit()
        ss.nonce = 0
    ss.setdefault("page", PAGES[0])
    ss.setdefault("norma_activa", "ISO9001")
    ss.setdefault("autosave", True)
    ss.setdefault("do_save", False)
    ss.setdefault("flash", None)


init_state()
A = ss.audit


def K(name):
    """Clave de widget ligada a la auditoría cargada (se renueva al cambiar de auditoría)."""
    return f"w{ss.nonce}_{name}"


def refresh_widgets():
    ss.nonce += 1


def go_to(page, norma=None, clause=None):
    ss.page = page
    if norma:
        ss.norma_activa = norma
        if norma not in ss.audit["auditoria"]["normas"]:
            ss.audit["auditoria"]["normas"].append(norma)
            ss.audit["auditoria"]["normas"].sort(key=D.STD_ORDER.index)
    if clause and norma:
        ss[f"cl_{norma}"] = clause


def flash(msg, kind="success"):
    ss.flash = (msg, kind)


def esc(x):
    return html.escape(str(x if x is not None else ""))


# ============================================================== componentes
def hero(title, subtitle=""):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)


def kpi(label, value, sub="", color="#0f2a4a"):
    st.markdown(f'<div class="kpi" style="border-top:4px solid {color}"><div class="kpi-l">{label}</div>'
                f'<div class="kpi-v" style="color:{color}">{value}</div><div class="kpi-s">{sub}</div></div>',
                unsafe_allow_html=True)


def badge(estado):
    cls = {"Evaluada": "b-ok", "En proceso": "b-prog", "Sin iniciar": "b-none"}.get(estado, "b-none")
    return f'<span class="badge {cls}">{estado}</span>'


def pct_txt(v):
    return "—" if v is None else f"{v:.1f}%"


def gauge(value, title="", height=230, color=None):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value if value is not None else 0,
        number={"suffix": "%", "font": {"size": 34, "color": "#0f172a"}, "valueformat": ".1f"},
        title={"text": title, "font": {"size": 14, "color": "#475569"}},
        gauge={"axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#94a3b8"},
               "bar": {"color": color or M.level_color(value), "thickness": 0.75},
               "bgcolor": "white", "borderwidth": 0,
               "steps": [{"range": [0, 50], "color": "#fee2e2"}, {"range": [50, 70], "color": "#fef3c7"},
                         {"range": [70, 90], "color": "#ecfccb"}, {"range": [90, 100], "color": "#dcfce7"}]}))
    fig.update_layout(height=height, margin=dict(l=25, r=25, t=50, b=10), paper_bgcolor="rgba(0,0,0,0)")
    return fig


def clause_bar(summary, title=""):
    cl = summary["clauses"]
    x = [f"{c['clause']}. {SHORT[c['clause']]}" for c in cl]
    y = [c["pct"] if c["pct"] is not None else 0 for c in cl]
    fig = go.Figure(go.Bar(x=x, y=y, marker_color=[M.level_color(c["pct"]) for c in cl],
                           text=[pct_txt(c["pct"]) for c in cl], textposition="outside",
                           hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>"))
    fig.add_hline(y=70, line_dash="dot", line_color="#64748b", annotation_text="Meta referencial 70%",
                  annotation_position="top left", annotation_font_size=10)
    fig.update_layout(title=title, height=360, yaxis=dict(range=[0, 112], title="% de cumplimiento"),
                      margin=dict(l=10, r=10, t=50, b=10), template="plotly_white", showlegend=False)
    return fig


def clause_gauges(summary):
    cl = summary["clauses"]
    fig = make_subplots(rows=1, cols=7, specs=[[{"type": "indicator"}] * 7])
    for i, c in enumerate(cl, start=1):
        fig.add_trace(go.Indicator(
            mode="gauge+number", value=c["pct"] if c["pct"] is not None else 0,
            number={"suffix": "%", "font": {"size": 16}, "valueformat": ".0f"},
            title={"text": f"C{c['clause']}<br><span style='font-size:10px'>{SHORT[c['clause']]}</span>",
                   "font": {"size": 12}},
            gauge={"axis": {"range": [0, 100], "visible": False}, "bar": {"color": M.level_color(c["pct"])},
                   "bgcolor": "#f1f5f9", "borderwidth": 0}), row=1, col=i)
    fig.update_layout(height=190, margin=dict(l=10, r=10, t=40, b=0), paper_bgcolor="rgba(0,0,0,0)")
    return fig


def distribution_donut(o):
    labels = ["Conformes (100%)", "Parciales (20–80%)", "No conformes (0%)", "No aplica", "Pendientes"]
    values = [o["conformes"], o["parciales"], o["no_conformes"], o["na"],
              o["total"] - o["conformes"] - o["parciales"] - o["no_conformes"] - o["na"]]
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=.6, sort=False,
                           marker_colors=["#16a34a", "#f59e0b", "#dc2626", "#94a3b8", "#e2e8f0"]))
    fig.update_layout(title="Distribución de respuestas", height=330, margin=dict(l=10, r=10, t=50, b=10),
                      legend=dict(orientation="h", y=-0.1))
    return fig


def findings_bar(counter):
    tipos = M.HALLAZGOS_ACCION + ["Conformidad"]
    fig = go.Figure(go.Bar(y=tipos, x=[counter.get(t, 0) for t in tipos], orientation="h",
                           marker_color=[M.HALLAZGO_COLORS[t] for t in tipos],
                           text=[counter.get(t, 0) for t in tipos], textposition="outside"))
    fig.update_layout(title="Hallazgos por tipo", height=330, margin=dict(l=10, r=30, t=50, b=10),
                      template="plotly_white", xaxis=dict(title="N.º", dtick=1))
    return fig


# ============================================================== sidebar
def sidebar():
    with st.sidebar:
        st.markdown("## 🛡️ SIG Audit")
        st.caption("Auditoría de Sistemas de Gestión Integrados\nISO 9001 · ISO 14001 · ISO 45001")
        st.radio("Navegación", PAGES, key="page", label_visibility="collapsed")
        st.divider()
        emp = A["empresa"].get("razon_social") or "Empresa sin registrar"
        st.markdown(f"**{esc(emp)}**  \n`{esc(A['auditoria'].get('codigo'))}`")
        for sid in M.evaluated_standards(A):
            o = M.compute(A, D.questions(sid))
            st.caption(f"{D.STANDARDS[sid]['icono']} {D.STANDARDS[sid]['corto']} · avance {o['avance']:.0f}% · "
                       f"cumpl. {pct_txt(o['pct'])}")
            st.progress(min(o["avance"] / 100, 1.0))
        c1, c2 = st.columns(2)
        if c1.button("💾 Guardar", width="stretch", type="primary"):
            ss.do_save = True
        with c2.popover("➕ Nueva", width="stretch"):
            st.write("Se iniciará una auditoría en blanco. Guarde antes la actual si desea conservarla.")
            st.button("Crear nueva auditoría", on_click=new_audit_cb, type="primary")
        st.toggle("Autoguardado", key="autosave",
                  help="Guarda automáticamente los cambios después de haber guardado la auditoría por primera vez.")
        if A.get("id"):
            st.caption(f"Registro N.º {A['id']} · actualizado {A.get('actualizado', '')[:16].replace('T', ' ')}")
        else:
            st.caption("Auditoría aún no guardada.")


def new_audit_cb():
    ss.audit = M.new_audit()
    refresh_widgets()
    ss.page = PAGES[1]
    flash("Se creó una nueva auditoría en blanco.")


# ============================================================== páginas
def page_dashboard():
    emp = A["empresa"].get("razon_social") or "Nueva auditoría"
    hero("Panel de control", f"{esc(emp)} · {esc(A['auditoria'].get('codigo'))} · "
                              f"{esc(A['auditoria'].get('tipo'))} · {esc(A['auditoria'].get('fecha'))}")
    stds = M.evaluated_standards(A)
    sums = {s: M.std_summary(A, s) for s in stds}
    pcts = [sums[s]["overall"]["pct"] for s in stds if sums[s]["overall"]["pct"] is not None]
    integ = sum(pcts) / len(pcts) if pcts else None
    tot_q = sum(sums[s]["overall"]["total"] for s in stds)
    done_q = sum(sums[s]["overall"]["completas"] for s in stds)
    hall = sum(sums[s]["overall"]["hallazgos_total"] for s in stds)
    ast = M.action_stats(A)
    c = st.columns(5)
    with c[0]:
        kpi("Normas en evaluación", len(stds), " · ".join(D.STANDARDS[s]["corto"] for s in stds) or "Ninguna")
    with c[1]:
        kpi("Avance de la auditoría", f"{(done_q / tot_q * 100) if tot_q else 0:.0f}%", f"{done_q} de {tot_q} preguntas")
    with c[2]:
        kpi("Cumplimiento integrado", pct_txt(integ), M.level(integ), M.level_color(integ))
    with c[3]:
        kpi("Hallazgos", hall, "NC, observaciones y OM", "#b91c1c" if hall else "#0f2a4a")
    with c[4]:
        kpi("Acciones vencidas", ast["vencidas"], f"{ast['total']} acciones registradas",
            "#b91c1c" if ast["vencidas"] else "#15803d")

    st.write("")
    if not stds:
        st.info("Comience registrando los **datos generales** y luego seleccione la norma a evaluar.")
    else:
        cols = st.columns(len(stds))
        for col, sid in zip(cols, stds):
            std = D.STANDARDS[sid]
            o = sums[sid]["overall"]
            with col.container(border=True):
                st.markdown(f"#### {std['icono']} {std['nombre']}")
                st.caption(std["titulo"])
                st.plotly_chart(gauge(o["pct"], "Cumplimiento"), width="stretch", key=f"dg_{sid}",
                                config={"displayModeBar": False})
                st.markdown(f"{badge(o['estado'])} &nbsp; Avance **{o['avance']:.0f}%** · "
                            f"Hallazgos **{o['hallazgos_total']}**", unsafe_allow_html=True)
                st.progress(o["avance"] / 100)
                st.button("Continuar checklist →", key=f"dgo_{sid}", on_click=go_to, args=(PAGES[3], sid),
                          width="stretch")

    st.markdown('<div class="section-title">Flujo de trabajo</div>', unsafe_allow_html=True)
    steps = [("1", "Datos generales", "Empresa, auditor y auditoría"), ("2", "Selección de norma", "ISO 9001, 14001, 45001"),
             ("3", "Checklist", "Evaluar, justificar y registrar evidencias"), ("4", "Resultados", "Indicadores y gráficos"),
             ("5", "Plan de acción", "Acciones correctivas y seguimiento"), ("6", "Informe", "PDF y Excel")]
    cols = st.columns(6)
    for col, (n, t, d) in zip(cols, steps):
        col.markdown(f'<div class="step"><b>Paso {n}</b><br><b style="color:#0f172a">{t}</b><br>{d}</div>',
                     unsafe_allow_html=True)

    faltan = [lbl for sec, f, lbl in [("empresa", "razon_social", "razón social"), ("empresa", "ruc", "RUC"),
                                      ("auditor", "nombres", "nombre del auditor"),
                                      ("auditoria", "objetivo", "objetivo"), ("auditoria", "alcance", "alcance")]
              if not str(A[sec].get(f, "")).strip()]
    if faltan:
        st.warning("Datos generales incompletos: falta " + ", ".join(faltan) + ".")
        st.button("Completar datos generales", on_click=go_to, args=(PAGES[1],))


# -------------------------------------------------------------- datos generales
def _txt(section, field, label, area=False, placeholder="", help=None, height=None):
    cur = A[section].get(field) or ""
    if area:
        v = st.text_area(label, value=str(cur), key=K(f"{section}_{field}"), placeholder=placeholder,
                         help=help, height=height or 100)
    else:
        v = st.text_input(label, value=str(cur), key=K(f"{section}_{field}"), placeholder=placeholder, help=help)
    A[section][field] = v
    return v


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def page_general():
    hero("1. Datos generales", "Registro de la empresa, del auditor y de la información de la auditoría")
    t1, t2, t3 = st.tabs(["🏢 1.1 Registro de la empresa", "👤 1.2 Datos del auditor", "📋 1.3 Información de la auditoría"])
    with t1:
        c1, c2 = st.columns(2)
        with c1:
            _txt("empresa", "razon_social", "Razón social o nombre de la empresa *")
            ruc = _txt("empresa", "ruc", "RUC *", placeholder="11 dígitos")
            if ruc and not re.fullmatch(r"\d{11}", ruc.strip()):
                st.caption(":red[El RUC debe tener 11 dígitos numéricos.]")
            _txt("empresa", "representante", "Representante legal o gerente general")
            _txt("empresa", "sector", "Sector económico o actividad empresarial")
            _txt("empresa", "direccion", "Dirección fiscal")
        with c2:
            _txt("empresa", "ubicacion", "Ubicación de la empresa", placeholder="Distrito, provincia, región")
            try:
                trab0 = int(A["empresa"].get("trabajadores") or 0)
            except (TypeError, ValueError):
                trab0 = 0
            A["empresa"]["trabajadores"] = st.number_input("Número de trabajadores", min_value=0, step=1,
                                                           value=trab0, key=K("empresa_trab"))
            _txt("empresa", "telefono", "Teléfono de contacto")
            mail = _txt("empresa", "correo", "Correo electrónico institucional")
            if mail and not EMAIL_RE.match(mail.strip()):
                st.caption(":red[Formato de correo no válido.]")
            _txt("empresa", "responsable_area", "Nombre del responsable del área auditada")
    with t2:
        c1, c2 = st.columns(2)
        with c1:
            _txt("auditor", "nombres", "Nombres y apellidos *")
            dni = _txt("auditor", "dni", "DNI", placeholder="8 dígitos")
            if dni and not re.fullmatch(r"\d{8}", dni.strip()):
                st.caption(":red[El DNI debe tener 8 dígitos numéricos.]")
            _txt("auditor", "cargo", "Cargo o puesto")
            _txt("auditor", "profesion", "Profesión")
        with c2:
            _txt("auditor", "especialidad", "Especialidad o formación como auditor",
                 placeholder="p. ej., Auditor interno ISO 9001/14001/45001")
            mail = _txt("auditor", "correo", "Correo electrónico")
            if mail and not EMAIL_RE.match(mail.strip()):
                st.caption(":red[Formato de correo no válido.]")
            _txt("auditor", "telefono", "Número de contacto")
            tipos = ["Interno", "Externo"]
            cur = A["auditor"].get("tipo") if A["auditor"].get("tipo") in tipos else "Interno"
            A["auditor"]["tipo"] = st.radio("Tipo de auditor", tipos, index=tipos.index(cur), horizontal=True,
                                            key=K("auditor_tipo"))
    with t3:
        c1, c2, c3 = st.columns(3)
        with c1:
            _txt("auditoria", "codigo", "Código de auditoría *")
        with c2:
            try:
                f0 = dt.date.fromisoformat(A["auditoria"].get("fecha"))
            except (TypeError, ValueError):
                f0 = dt.date.today()
            A["auditoria"]["fecha"] = st.date_input("Fecha de auditoría", value=f0, format="DD/MM/YYYY",
                                                    key=K("aud_fecha")).isoformat()
        with c3:
            tipos = ["Interna", "Externa", "Diagnóstico inicial"]
            cur = A["auditoria"].get("tipo") if A["auditoria"].get("tipo") in tipos else "Interna"
            A["auditoria"]["tipo"] = st.selectbox("Tipo de auditoría", tipos, index=tipos.index(cur),
                                                  key=K("aud_tipo"))
        A["auditoria"]["normas"] = st.multiselect(
            "Norma(s) que se evaluarán", D.STD_ORDER, default=[s for s in A["auditoria"]["normas"] if s in D.STD_ORDER],
            format_func=lambda s: f"{D.STANDARDS[s]['nombre']} – {D.STANDARDS[s]['titulo']}", key=K("aud_normas"))
        _txt("auditoria", "objetivo", "Objetivo de la auditoría *", area=True,
             placeholder="p. ej., Determinar el grado de conformidad del sistema de gestión con los requisitos de la norma...")
        _txt("auditoria", "alcance", "Alcance de la auditoría *", area=True)
        _txt("auditoria", "procesos", "Procesos, actividades o áreas que serán evaluadas", area=True)
        _txt("auditoria", "responsable", "Responsable del área auditada")

    req = [A["empresa"]["razon_social"], A["empresa"]["ruc"], A["auditor"]["nombres"], A["auditoria"]["codigo"],
           A["auditoria"]["objetivo"], A["auditoria"]["alcance"]]
    done = sum(bool(str(x).strip()) for x in req)
    st.divider()
    c1, c2 = st.columns([3, 1])
    c1.progress(done / len(req), text=f"Campos obligatorios completos: {done}/{len(req)}")
    c2.button("Continuar a selección de norma →", type="primary", on_click=go_to, args=(PAGES[2],), width="stretch")


# -------------------------------------------------------------- selección de norma
def page_select():
    hero("2. Selección de la norma ISO", "Elija el sistema de gestión que desea auditar")
    cols = st.columns(3, gap="large")
    for col, sid in zip(cols, D.STD_ORDER):
        std = D.STANDARDS[sid]
        o = M.compute(A, D.questions(sid))
        nsub = len(D.subclauses(sid))
        grad = {"ISO9001": "linear-gradient(145deg,#1e3a8a,#2563eb)",
                "ISO14001": "linear-gradient(145deg,#14532d,#16a34a)",
                "ISO45001": "linear-gradient(145deg,#7c2d12,#ea580c)"}[sid]
        with col:
            st.markdown(f"""
            <div class="std-card" style="background:{grad}">
              <div class="ico">{std['icono']}</div>
              <h3>{std['nombre']}</h3>
              <div class="sub">{std['titulo']}</div>
              <div class="desc">{std['descripcion']}</div>
              <div class="meta">Cláusulas 4 a 10 · {nsub} subcláusulas · {o['total']} preguntas<br>
              Avance: <b>{o['avance']:.0f}%</b> · Cumplimiento: <b>{pct_txt(o['pct'])}</b></div>
            </div>""", unsafe_allow_html=True)
            st.write("")
            st.button(f"Ingresar al checklist {std['corto']} →", key=f"sel_{sid}", type="primary",
                      on_click=go_to, args=(PAGES[3], sid), width="stretch")


# -------------------------------------------------------------- checklist
def set_clause(sid, c):
    ss[f"cl_{sid}"] = c


def move_sub(key, codes, step):
    cur = ss.get(key, codes[0])
    i = codes.index(cur) if cur in codes else 0
    ss[key] = codes[max(0, min(len(codes) - 1, i + step))]


def remove_attachment(qid, idx):
    adj = ss.audit["respuestas"][qid]["adjuntos"]
    if 0 <= idx < len(adj):
        adj.pop(idx)


def render_question(q):
    qid = q["id"]
    resp = A["respuestas"].setdefault(qid, M.empty_resp())
    state = M.q_state(resp)
    icon = {"completa": "🟢", "incompleta": "🟠", "pendiente": "⚪"}[state]
    with st.container(border=True):
        st.markdown(f'<div class="qhead">{icon} <span class="qnum">{q["num"]}</span>{esc(q["texto"])}</div>',
                    unsafe_allow_html=True)
        c1, c2 = st.columns([3, 2])
        opts = M.SCORE_OPTIONS
        cur = resp.get("score")
        idx = opts.index(cur) if cur in opts else 0
        val = c1.selectbox("Nivel de cumplimiento", opts, index=idx, format_func=M.score_label,
                           key=K(f"sc_{qid}"))
        resp["score"] = val
        hcur = resp.get("hallazgo") if resp.get("hallazgo") in M.HALLAZGO_OPTIONS else M.SIN_CLASIFICAR
        resp["hallazgo"] = c2.selectbox("Clasificación del hallazgo", M.HALLAZGO_OPTIONS,
                                        index=M.HALLAZGO_OPTIONS.index(hcur), key=K(f"h_{qid}"),
                                        help="Independiente del porcentaje: el auditor decide la gravedad.")
        if val == M.NA:
            resp["justificacion_na"] = st.text_area(
                "Justificación de «No aplica» *", value=resp.get("justificacion_na", ""), key=K(f"jna_{qid}"),
                height=80, placeholder="Explique por qué este requisito no aplica a la organización o al alcance...")
            if not resp["justificacion_na"].strip():
                st.caption(":red[⚠ Obligatorio: la pregunta no se considera evaluada sin justificación.]")
        elif val is not None and val < 100:
            resp["justificacion"] = st.text_area(
                "Justificación del incumplimiento o cumplimiento parcial *", value=resp.get("justificacion", ""),
                key=K(f"j_{qid}"), height=90,
                placeholder="¿Por qué no alcanza el 100%? ¿Qué deficiencias se identificaron? ¿Qué debe mejorar?")
            if not resp["justificacion"].strip():
                st.caption(":red[⚠ Obligatorio: la pregunta no se considera evaluada sin justificación.]")

        has_ev = any(str(resp.get(k, "")).strip() for k in
                     ("evidencia", "documentos", "codigos", "observaciones", "responsable")) or resp.get("adjuntos")
        n_adj = len(resp.get("adjuntos") or [])
        with st.expander(f"📎 Evidencias y observaciones{' · ✔ registradas' if has_ev else ''}"
                         f"{f' · {n_adj} adjunto(s)' if n_adj else ''}", expanded=False):
            e1, e2 = st.columns(2)
            resp["evidencia"] = e1.text_area("Evidencia objetiva encontrada", value=resp.get("evidencia", ""),
                                             key=K(f"ev_{qid}"), height=90)
            resp["observaciones"] = e2.text_area("Observaciones del auditor", value=resp.get("observaciones", ""),
                                                 key=K(f"ob_{qid}"), height=90)
            e3, e4, e5 = st.columns(3)
            resp["documentos"] = e3.text_input("Documentos revisados", value=resp.get("documentos", ""),
                                               key=K(f"doc_{qid}"))
            resp["codigos"] = e4.text_input("Códigos o nombres de los documentos", value=resp.get("codigos", ""),
                                            key=K(f"cod_{qid}"), placeholder="p. ej., PR-SGC-001 v.02")
            resp["responsable"] = e5.text_input("Área o responsable relacionado", value=resp.get("responsable", ""),
                                                key=K(f"resp_{qid}"))
            upk = ss.setdefault(f"upk_{qid}", 0)
            files = st.file_uploader(f"Fotografías o archivos adjuntos (máx. {MAX_FILE_MB} MB c/u)",
                                     accept_multiple_files=True, key=K(f"up_{qid}_{upk}"),
                                     type=["png", "jpg", "jpeg", "webp", "pdf", "docx", "xlsx", "txt"])
            if files:
                for f in files:
                    data = f.getvalue()
                    if len(data) > MAX_FILE_MB * 1024 * 1024:
                        st.warning(f"«{f.name}» supera {MAX_FILE_MB} MB y no se adjuntó.")
                        continue
                    resp["adjuntos"].append({"name": f.name, "type": f.type or "", "size": len(data),
                                             "data": base64.b64encode(data).decode()})
                ss[f"upk_{qid}"] = upk + 1
                st.rerun()
            for i, adj in enumerate(resp.get("adjuntos") or []):
                a1, a2, a3 = st.columns([1, 4, 1])
                raw = base64.b64decode(adj["data"])
                if adj.get("type", "").startswith("image/"):
                    a1.image(raw, width=80)
                else:
                    a1.markdown("📄")
                a2.download_button(f"⬇ {adj['name']} ({adj.get('size', 0) / 1024:.0f} KB)", data=raw,
                                   file_name=adj["name"], mime=adj.get("type") or None, key=K(f"dl_{qid}_{i}"))
                a3.button("🗑️", key=K(f"rm_{qid}_{i}"), on_click=remove_attachment, args=(qid, i),
                          help="Eliminar adjunto")


def page_checklist():
    sid = ss.norma_activa if ss.norma_activa in D.STD_ORDER else "ISO9001"
    std = D.STANDARDS[sid]
    hero(f"{std['icono']} Checklist {std['nombre']}", f"{std['titulo']} · Cláusulas 4 a 10")
    sel = st.segmented_control("Norma", D.STD_ORDER, default=sid, key=K("chk_std"),
                               format_func=lambda s: f"{D.STANDARDS[s]['icono']} {D.STANDARDS[s]['corto']}",
                               label_visibility="collapsed")
    if sel and sel != sid:
        go_to(PAGES[3], sel)
        st.rerun()

    summ = M.std_summary(A, sid)
    o = summ["overall"]
    c = st.columns(4)
    with c[0]:
        kpi("Cumplimiento de la norma", pct_txt(o["pct"]), M.level(o["pct"]), M.level_color(o["pct"]))
    with c[1]:
        kpi("Avance", f"{o['avance']:.0f}%", f"{o['completas']} de {o['total']} preguntas evaluadas")
    with c[2]:
        kpi("Pendientes / sin justificar", f"{o['pendientes']} / {o['incompletas']}", "requieren atención",
            "#b45309" if (o["pendientes"] or o["incompletas"]) else "#15803d")
    with c[3]:
        kpi("Estado", o["estado"], f"{o['na']} no aplicables · {o['hallazgos_total']} hallazgos")

    st.markdown('<div class="section-title">Cláusulas</div>', unsafe_allow_html=True)
    active = ss.get(f"cl_{sid}", "4")
    rows = [summ["clauses"][:4], summ["clauses"][4:]]
    for row in rows:
        cols = st.columns(4)
        for col, cl in zip(cols, row):
            with col:
                is_act = cl["clause"] == active
                st.markdown(f"""
                <div class="cl-card {'active' if is_act else ''}">
                  <div class="cl-num">Cláusula {cl['clause']}</div>
                  <div class="cl-name">{cl['name']}</div>
                  <div class="cl-pct" style="color:{M.level_color(cl['pct'])}">{pct_txt(cl['pct'])}</div>
                  <div class="bar"><div style="width:{cl['avance']:.0f}%;background:{std['color']}"></div></div>
                  {badge(cl['estado'])} <span style="font-size:.75rem;color:#64748b">&nbsp;{cl['completas']}/{cl['total']} preguntas</span>
                </div>""", unsafe_allow_html=True)
                st.button("Abierta ✓" if is_act else "Abrir", key=K(f"open_{sid}_{cl['clause']}"),
                          on_click=set_clause, args=(sid, cl["clause"]), width="stretch",
                          type="primary" if is_act else "secondary")

    # ---- detalle de la cláusula activa
    cl = next(x for x in summ["clauses"] if x["clause"] == active)
    st.divider()
    st.markdown(f"### Cláusula {cl['clause']}: {cl['name']} &nbsp; {badge(cl['estado'])}", unsafe_allow_html=True)
    if cl["estado"] != "Evaluada":
        msg = []
        if cl["pendientes"]:
            msg.append(f"{cl['pendientes']} pregunta(s) sin responder")
        if cl["incompletas"]:
            msg.append(f"{cl['incompletas']} sin justificación obligatoria")
        st.info("La cláusula no puede figurar como **evaluada** mientras existan pendientes: " + " y ".join(msg) + ".")

    subs = D.subclauses(sid, active)
    subsumm = {s["code"]: s for s in summ["subs"] if s["clause"] == active}
    df = pd.DataFrame([{"Subcláusula": s["code"], "Requisito": s["title"],
                        "Cumplimiento": subsumm[s["code"]]["pct"],
                        "Avance": f"{subsumm[s['code']]['completas']}/{subsumm[s['code']]['total']}",
                        "Estado": subsumm[s["code"]]["estado"]} for s in subs])
    st.dataframe(df, hide_index=True, width="stretch",
                 column_config={"Cumplimiento": st.column_config.ProgressColumn(
                     "Cumplimiento", min_value=0, max_value=100, format="%.1f%%")})

    codes = [s["code"] for s in subs]
    skey = K(f"sub_{sid}_{active}")
    if ss.get(skey) not in codes:
        ss[skey] = codes[0]
    st.selectbox("Subapartado a evaluar", codes, key=skey,
                 format_func=lambda c: f"{c} · {D.SUB_INDEX[(sid, c)]['title']}")
    sub = D.SUB_INDEX[(sid, ss[skey])]
    st.markdown(f"#### {sub['code']} {sub['title']}")
    for q in sub["questions"]:
        render_question(q)

    n1, n2, n3 = st.columns([1, 2, 1])
    i = codes.index(ss[skey])
    n1.button("← Subapartado anterior", on_click=move_sub, args=(skey, codes, -1), disabled=i == 0,
              width="stretch", key=K("prev_sub"))
    n3.button("Siguiente subapartado →", on_click=move_sub, args=(skey, codes, 1), disabled=i == len(codes) - 1,
              width="stretch", key=K("next_sub"), type="primary")
    clauses = list(D.CLAUSES)
    if i == len(codes) - 1 and active != clauses[-1]:
        nxt = clauses[clauses.index(active) + 1]
        n2.button(f"Ir a la cláusula {nxt}: {D.CLAUSES[nxt]} →", on_click=set_clause, args=(sid, nxt),
                  width="stretch", key=K("next_cl"))
    if o["estado"] == "Evaluada":
        st.success("✅ Todas las preguntas de esta norma están evaluadas.")
        st.button("Ver panel de resultados →", on_click=go_to, args=(PAGES[4],), type="primary")


# -------------------------------------------------------------- resultados
def results_for(sid):
    summ = M.std_summary(A, sid)
    o = summ["overall"]
    if o["respondidas"] == 0:
        st.info("Esta norma aún no tiene respuestas registradas.")
        st.button("Ir al checklist", key=f"rgo_{sid}", on_click=go_to, args=(PAGES[3], sid))
        return
    if o["estado"] != "Evaluada":
        st.warning(f"Evaluación incompleta: {o['pendientes']} pregunta(s) pendiente(s) y {o['incompletas']} sin "
                   f"justificación. Los resultados mostrados son parciales.")
    else:
        st.success("Evaluación completa de la norma.")
    c1, c2 = st.columns([1, 2])
    with c1:
        st.plotly_chart(gauge(o["pct"], f"Cumplimiento general · {M.level(o['pct'])}", height=270),
                        width="stretch", key=f"rg_{sid}", config={"displayModeBar": False})
    with c2:
        r1 = st.columns(4)
        with r1[0]:
            kpi("Total preguntas", o["total"], f"{o['respondidas']} evaluadas")
        with r1[1]:
            kpi("Conformes", o["conformes"], "100%", "#15803d")
        with r1[2]:
            kpi("Cumplimiento parcial", o["parciales"], "20% – 80%", "#d97706")
        with r1[3]:
            kpi("No conformes", o["no_conformes"], "0%", "#b91c1c")
        st.write("")
        r2 = st.columns(4)
        with r2[0]:
            kpi("No aplicables", o["na"], "excluidas del cálculo", "#64748b")
        with r2[1]:
            kpi("Hallazgos", o["hallazgos_total"], "sin contar conformidades", "#7c3aed")
        with r2[2]:
            kpi("NC mayores", o["hallazgos"].get("No conformidad mayor", 0), "", "#b91c1c")
        with r2[3]:
            kpi("NC menores", o["hallazgos"].get("No conformidad menor", 0), "", "#d97706")
    st.plotly_chart(clause_gauges(summ), width="stretch", key=f"rcg_{sid}", config={"displayModeBar": False})
    st.plotly_chart(clause_bar(summ, "Cumplimiento por cláusula"), width="stretch", key=f"rcb_{sid}")
    c1, c2 = st.columns(2)
    c1.plotly_chart(distribution_donut(o), width="stretch", key=f"rd_{sid}")
    c2.plotly_chart(findings_bar(o["hallazgos"]), width="stretch", key=f"rf_{sid}")

    st.markdown('<div class="section-title">Resultados por cláusula</div>', unsafe_allow_html=True)
    df = pd.DataFrame([{"Cláusula": c["clause"], "Denominación": c["name"], "Cumplimiento": c["pct"],
                        "Nivel": M.level(c["pct"]), "Estado": c["estado"], "Preguntas": c["total"],
                        "Conformes": c["conformes"], "Parciales": c["parciales"], "No conformes": c["no_conformes"],
                        "N/A": c["na"], "Hallazgos": c["hallazgos_total"]} for c in summ["clauses"]])
    st.dataframe(df, hide_index=True, width="stretch", column_config={
        "Cumplimiento": st.column_config.ProgressColumn("Cumplimiento", min_value=0, max_value=100, format="%.1f%%")})
    with st.expander("Detalle por subcláusula"):
        df = pd.DataFrame([{"Subcláusula": s["code"], "Requisito": s["title"], "Cumplimiento": s["pct"],
                            "Estado": s["estado"]} for s in summ["subs"]])
        st.dataframe(df, hide_index=True, width="stretch", column_config={
            "Cumplimiento": st.column_config.ProgressColumn("Cumplimiento", min_value=0, max_value=100,
                                                            format="%.1f%%")})
    st.markdown('<div class="section-title">Hallazgos identificados</div>', unsafe_allow_html=True)
    fl = M.findings(A, [sid])
    if fl:
        st.dataframe(pd.DataFrame([{"Tipo": f["hallazgo"], "Req.": f["code"], "N.º": f["num"],
                                    "Cumplimiento": f"{f['score']}%" if isinstance(f["score"], int) else "N/A",
                                    "Justificación / descripción": f["justificacion"] or f["pregunta"]} for f in fl]),
                     hide_index=True, width="stretch")
    else:
        st.caption("No se han clasificado hallazgos (distintos de conformidad) para esta norma.")


def page_results():
    hero("📊 Panel de resultados", "Indicadores de cumplimiento por norma, cláusula y subcláusula")
    stds = M.evaluated_standards(A) or D.STD_ORDER
    tabs = st.tabs([f"{D.STANDARDS[s]['icono']} {D.STANDARDS[s]['nombre']}" for s in stds] + ["🔗 Resumen integrado"])
    for tab, sid in zip(tabs, stds):
        with tab:
            results_for(sid)
    with tabs[-1]:
        sums = {s: M.std_summary(A, s) for s in stds}
        cols = st.columns(len(stds))
        for col, sid in zip(cols, stds):
            col.plotly_chart(gauge(sums[sid]["overall"]["pct"], D.STANDARDS[sid]["corto"], height=220,
                                   color=D.STANDARDS[sid]["color"]),
                             width="stretch", key=f"ig_{sid}", config={"displayModeBar": False})
        fig = go.Figure()
        for sid in stds:
            fig.add_trace(go.Bar(name=D.STANDARDS[sid]["corto"],
                                 x=[f"{c['clause']}. {SHORT[c['clause']]}" for c in sums[sid]["clauses"]],
                                 y=[c["pct"] for c in sums[sid]["clauses"]], marker_color=D.STANDARDS[sid]["color"],
                                 text=[pct_txt(c["pct"]) for c in sums[sid]["clauses"]], textposition="outside"))
        fig.update_layout(barmode="group", height=420, template="plotly_white", title="Comparativo por cláusula",
                          yaxis=dict(range=[0, 115], title="% de cumplimiento"), margin=dict(l=10, r=10, t=50, b=10),
                          legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, width="stretch", key="ig_bar")
        rows = []
        for c in D.CLAUSES:
            r = {"Cláusula": f"{c}. {D.CLAUSES[c]}"}
            vals = []
            for sid in stds:
                p = next(x for x in sums[sid]["clauses"] if x["clause"] == c)["pct"]
                r[D.STANDARDS[sid]["corto"]] = p
                if p is not None:
                    vals.append(p)
            r["Promedio integrado"] = sum(vals) / len(vals) if vals else None
            rows.append(r)
        cfg = {k: st.column_config.ProgressColumn(k, min_value=0, max_value=100, format="%.1f%%")
               for k in [D.STANDARDS[s]["corto"] for s in stds] + ["Promedio integrado"]}
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", column_config=cfg)


# -------------------------------------------------------------- plan de acción
def add_action_cb():
    ss.audit["acciones"].append(M.empty_action())


def import_cb():
    n = M.import_findings(ss.audit)
    flash(f"Se importaron {n} hallazgo(s) al plan de acción." if n else
          "No hay hallazgos nuevos para importar (NC mayor/menor, observación u oportunidad de mejora).",
          "success" if n else "info")


def delete_action_cb(aid):
    ss.audit["acciones"] = [a for a in ss.audit["acciones"] if a["id"] != aid]


def _date(v):
    return M._to_date(v)


def page_actions():
    hero("🛠️ Plan de acción y seguimiento", "Gestión de los hallazgos y verificación de las acciones correctivas")
    s = M.action_stats(A)
    c = st.columns(6)
    for col, (lbl, val, color) in zip(c, [("Acciones", s["total"], "#0f2a4a"), ("Pendientes", s["pendientes"], "#64748b"),
                                          ("En proceso", s["proceso"], "#d97706"),
                                          ("Implementadas", s["implementadas"], "#15803d"),
                                          ("Vencidas", s["vencidas"], "#b91c1c"),
                                          ("Eficaces", s["eficaces"], "#1d4ed8")]):
        with col:
            kpi(lbl, val, "", color)
    st.progress(s["avance"] / 100, text=f"Avance del plan de acción: {s['avance']:.0f}% implementado")

    b1, b2, _ = st.columns([1.3, 1, 2])
    b1.button("📥 Importar hallazgos del checklist", on_click=import_cb, type="primary", width="stretch")
    b2.button("➕ Agregar acción manual", on_click=add_action_cb, width="stretch")

    acts = A["acciones"]
    if not acts:
        st.info("No hay acciones registradas. Importe los hallazgos clasificados en el checklist o agregue una acción.")
        return

    f1, f2, f3 = st.columns(3)
    fe = f1.multiselect("Filtrar por estado", M.ESTADOS_ACCION, key=K("f_estado"))
    fn = f2.multiselect("Filtrar por norma", [D.STANDARDS[x]["nombre"] for x in D.STD_ORDER], key=K("f_norma"))
    ft = f3.multiselect("Filtrar por tipo", M.HALLAZGOS_ACCION, key=K("f_tipo"))
    view = [a for a in acts if (not fe or a["estado"] in fe) and (not fn or a["norma"] in fn) and
            (not ft or a["tipo"] in ft)]

    df = pd.DataFrame([{"ID": a["id"], "Tipo": a["tipo"], "Norma": a["norma"], "Cláusula": a["clausula"],
                        "Descripción": a["descripcion"][:120], "Responsable": a["responsable"],
                        "Fecha límite": _date(a["fecha_limite"]), "Estado": a["estado"],
                        "Vencida": "⚠️ Sí" if M.action_overdue(a) else "No", "Verificación": a["verificacion"]}
                       for a in view])
    st.dataframe(df, hide_index=True, width="stretch",
                 column_config={"Fecha límite": st.column_config.DateColumn(format="DD/MM/YYYY")})

    norm_opts = [""] + [D.STANDARDS[x]["nombre"] for x in D.STD_ORDER]
    for a in view:
        aid = a["id"]
        dot = "🔴" if M.action_overdue(a) else {"Pendiente": "⚪", "En proceso": "🟡", "Implementada": "🟢",
                                                "Cerrada (verificada)": "✅", "Cancelada": "⛔"}.get(a["estado"], "⚪")
        title = f"{dot} [{a['tipo']}] {a['norma']} {a['clausula']} – {(a['descripcion'] or 'Nueva acción')[:90]} · {a['estado']}"
        with st.expander(title):
            a["descripcion"] = st.text_area("Descripción del hallazgo", value=a["descripcion"], key=K(f"ad_{aid}"),
                                            height=80)
            c1, c2, c3 = st.columns(3)
            a["norma"] = c1.selectbox("Norma relacionada", norm_opts,
                                      index=norm_opts.index(a["norma"]) if a["norma"] in norm_opts else 0,
                                      key=K(f"an_{aid}"))
            a["clausula"] = c2.text_input("Cláusula relacionada", value=a["clausula"], key=K(f"ac_{aid}"))
            a["tipo"] = c3.selectbox("Tipo de hallazgo", M.HALLAZGOS_ACCION,
                                     index=M.HALLAZGOS_ACCION.index(a["tipo"]) if a["tipo"] in M.HALLAZGOS_ACCION else 1,
                                     key=K(f"at_{aid}"))
            c1, c2 = st.columns(2)
            a["causa"] = c1.text_area("Causa identificada (análisis de causa raíz)", value=a["causa"],
                                      key=K(f"aca_{aid}"), height=80)
            a["accion"] = c2.text_area("Acción correctiva propuesta", value=a["accion"], key=K(f"aac_{aid}"),
                                       height=80)
            c1, c2, c3, c4 = st.columns(4)
            a["responsable"] = c1.text_input("Responsable de implementar", value=a["responsable"],
                                             key=K(f"ar_{aid}"))
            d = c2.date_input("Fecha de inicio", value=_date(a["fecha_inicio"]), format="DD/MM/YYYY",
                              key=K(f"afi_{aid}"))
            a["fecha_inicio"] = d.isoformat() if d else None
            d = c3.date_input("Fecha límite de implementación", value=_date(a["fecha_limite"]), format="DD/MM/YYYY",
                              key=K(f"afl_{aid}"))
            a["fecha_limite"] = d.isoformat() if d else None
            a["estado"] = c4.selectbox("Estado de cumplimiento", M.ESTADOS_ACCION,
                                       index=M.ESTADOS_ACCION.index(a["estado"]) if a["estado"] in M.ESTADOS_ACCION else 0,
                                       key=K(f"aes_{aid}"))
            if a["fecha_inicio"] and a["fecha_limite"] and a["fecha_limite"] < a["fecha_inicio"]:
                st.caption(":red[La fecha límite es anterior a la fecha de inicio.]")
            st.markdown("**Verificación de la implementación**")
            c1, c2, c3 = st.columns([2, 1, 1])
            a["evidencia_cierre"] = c1.text_area("Evidencia de cierre", value=a["evidencia_cierre"],
                                                 key=K(f"aev_{aid}"), height=70)
            d = c2.date_input("Fecha de verificación", value=_date(a["fecha_verificacion"]), format="DD/MM/YYYY",
                              key=K(f"afv_{aid}"))
            a["fecha_verificacion"] = d.isoformat() if d else None
            a["verificacion"] = c3.selectbox("Resultado de la verificación", M.VERIFICACION,
                                             index=M.VERIFICACION.index(a["verificacion"]) if a["verificacion"] in M.VERIFICACION else 0,
                                             key=K(f"ave_{aid}"))
            if a["estado"] == "Cerrada (verificada)" and not a["evidencia_cierre"].strip():
                st.caption(":orange[Se recomienda registrar la evidencia de cierre antes de cerrar la acción.]")
            st.button("🗑️ Eliminar acción", key=K(f"adel_{aid}"), on_click=delete_action_cb, args=(aid,))

    st.markdown('<div class="section-title">Seguimiento</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    est = pd.Series([a["estado"] for a in acts]).value_counts()
    fig = go.Figure(go.Pie(labels=est.index, values=est.values, hole=.55,
                           marker_colors=["#94a3b8", "#f59e0b", "#22c55e", "#15803d", "#475569"]))
    fig.update_layout(title="Acciones por estado", height=320, margin=dict(l=10, r=10, t=50, b=10))
    c1.plotly_chart(fig, width="stretch", key="act_pie")
    ver = pd.Series([a["verificacion"] for a in acts]).value_counts()
    fig = go.Figure(go.Bar(x=ver.values, y=ver.index, orientation="h", marker_color="#1d4ed8",
                           text=ver.values, textposition="outside"))
    fig.update_layout(title="Resultado de la verificación", height=320, template="plotly_white",
                      margin=dict(l=10, r=30, t=50, b=10), xaxis=dict(dtick=1))
    c2.plotly_chart(fig, width="stretch", key="act_ver")


# -------------------------------------------------------------- informes
def auto_text_cb():
    ss.audit["conclusiones"] = M.auto_conclusions(ss.audit)
    ss.audit["recomendaciones"] = M.auto_recommendations(ss.audit)
    refresh_widgets()


def page_reports():
    hero("📄 Generación de informes", "Informe profesional en PDF y exportación de resultados a Excel")
    stds = M.evaluated_standards(A)
    if not stds:
        st.info("Aún no hay normas evaluadas.")
        return
    inc = st.multiselect("Normas a incluir en el informe", stds, default=stds, key=K("rep_stds"),
                         format_func=lambda s: D.STANDARDS[s]["nombre"])
    probs = []
    if not A["empresa"]["razon_social"].strip():
        probs.append("razón social de la empresa")
    if not A["auditor"]["nombres"].strip():
        probs.append("nombre del auditor")
    if not A["auditoria"]["objetivo"].strip():
        probs.append("objetivo de la auditoría")
    if probs:
        st.warning("Faltan datos generales: " + ", ".join(probs) + ".")
    for sid in inc:
        o = M.compute(A, D.questions(sid))
        if o["estado"] != "Evaluada":
            st.warning(f"{D.STANDARDS[sid]['nombre']}: evaluación incompleta ({o['pendientes']} pendientes, "
                       f"{o['incompletas']} sin justificar). El informe se generará con resultados parciales.")

    st.markdown('<div class="section-title">Conclusiones y recomendaciones</div>', unsafe_allow_html=True)
    st.button("✨ Generar borrador automático a partir de los resultados", on_click=auto_text_cb)
    A["conclusiones"] = st.text_area("Conclusiones", value=A.get("conclusiones", ""), key=K("concl"), height=170,
                                     placeholder="Si se deja vacío, el informe incluirá conclusiones generadas automáticamente.")
    A["recomendaciones"] = st.text_area("Recomendaciones", value=A.get("recomendaciones", ""), key=K("recom"),
                                        height=140)

    st.markdown('<div class="section-title">Descargas</div>', unsafe_allow_html=True)
    code = re.sub(r"[^A-Za-z0-9_-]+", "_", A["auditoria"].get("codigo") or "auditoria")
    c1, c2, c3 = st.columns(3)
    with c1.container(border=True):
        st.markdown("#### 📕 Informe PDF")
        st.caption("Portada, datos, metodología, resultados, checklist, justificaciones, evidencias, hallazgos, "
                   "plan de acción, conclusiones y firmas.")
        if st.button("Generar PDF", type="primary", width="stretch", disabled=not inc):
            with st.spinner("Generando informe..."):
                ss.pdf_bytes = R.build_pdf(A, inc)
        if ss.get("pdf_bytes"):
            st.download_button("⬇️ Descargar PDF", ss.pdf_bytes, file_name=f"Informe_{code}.pdf",
                               mime="application/pdf", width="stretch")
    with c2.container(border=True):
        st.markdown("#### 📗 Resultados en Excel")
        st.caption("Datos generales, resumen, cláusulas, subcláusulas, checklist por norma, hallazgos y plan de acción.")
        if st.button("Generar Excel", type="primary", width="stretch", disabled=not inc):
            ss.xlsx_bytes = R.build_excel(A, inc)
        if ss.get("xlsx_bytes"):
            st.download_button("⬇️ Descargar Excel", ss.xlsx_bytes, file_name=f"Resultados_{code}.xlsx",
                               mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               width="stretch")
    with c3.container(border=True):
        st.markdown("#### 🗄️ Respaldo de la auditoría")
        st.caption("Archivo JSON con todos los datos (incluye adjuntos). Puede importarse en el Historial.")
        st.download_button("⬇️ Descargar JSON", json.dumps(A, ensure_ascii=False, indent=1),
                           file_name=f"Auditoria_{code}.json", mime="application/json", width="stretch")


# -------------------------------------------------------------- historial
def load_cb(aid):
    a = S.load_audit(aid)
    if a:
        ss.audit = a
        refresh_widgets()
        ss.pdf_bytes = ss.xlsx_bytes = None
        ss.page = PAGES[0]
        flash(f"Auditoría {a['auditoria'].get('codigo')} cargada.")


def delete_cb(aid):
    S.delete_audit(aid)
    if ss.audit.get("id") == aid:
        ss.audit["id"] = None
    flash("Auditoría eliminada del historial.", "info")


def page_history():
    hero("🗂️ Historial de auditorías", "Consultar, continuar, comparar y respaldar auditorías")
    rows = S.list_audits()
    if not rows:
        st.info("Todavía no hay auditorías guardadas. Use **💾 Guardar** en la barra lateral.")
    else:
        df = pd.DataFrame([{"ID": r["id"], "Código": r["codigo"], "Empresa": r["empresa"], "Fecha": r["fecha"],
                            "Tipo": r["tipo"], "Auditor": r["auditor"],
                            **{D.STANDARDS[s]["corto"]: (r["resumen"].get(s) or {}).get("pct") for s in D.STD_ORDER},
                            "Actualizado": (r["actualizado"] or "")[:16].replace("T", " ")} for r in rows])
        cfg = {D.STANDARDS[s]["corto"]: st.column_config.ProgressColumn(
            D.STANDARDS[s]["corto"], min_value=0, max_value=100, format="%.1f%%") for s in D.STD_ORDER}
        st.dataframe(df, hide_index=True, width="stretch", column_config=cfg)

        labels = {r["id"]: f"#{r['id']} · {r['codigo']} · {r['empresa'] or 's/n'} · {r['fecha']}" for r in rows}
        c1, c2, c3 = st.columns([3, 1, 1])
        sel = c1.selectbox("Seleccione una auditoría", list(labels), format_func=labels.get, key=K("h_sel"))
        c2.button("📂 Abrir / continuar", on_click=load_cb, args=(sel,), type="primary", width="stretch")
        with c3.popover("🗑️ Eliminar", width="stretch"):
            st.write(f"¿Eliminar definitivamente {labels[sel]}? Esta acción no se puede deshacer.")
            st.button("Sí, eliminar", on_click=delete_cb, args=(sel,), type="primary", key=K("h_del"))

        st.markdown('<div class="section-title">Comparar resultados entre fechas</div>', unsafe_allow_html=True)
        c1, c2 = st.columns([3, 1])
        comp = c1.multiselect("Auditorías a comparar", list(labels), default=list(labels)[:min(3, len(labels))],
                              format_func=labels.get, key=K("h_comp"))
        std = c2.selectbox("Norma", D.STD_ORDER, format_func=lambda s: D.STANDARDS[s]["corto"], key=K("h_std"))
        sel_rows = sorted([r for r in rows if r["id"] in comp and std in r["resumen"]], key=lambda r: (r["fecha"], r["id"]))
        if sel_rows:
            fig = go.Figure()
            palette = ["#0f2a4a", "#1d4ed8", "#0e7490", "#16a34a", "#f59e0b", "#dc2626", "#7c3aed"]
            for i, r in enumerate(sel_rows):
                cls = r["resumen"][std].get("clauses", {})
                fig.add_trace(go.Bar(name=f"{r['codigo']} ({r['fecha']})", x=[f"{c}. {SHORT[c]}" for c in D.CLAUSES],
                                     y=[cls.get(c) for c in D.CLAUSES], marker_color=palette[i % len(palette)]))
            fig.update_layout(barmode="group", height=400, template="plotly_white",
                              title=f"{D.STANDARDS[std]['nombre']}: cumplimiento por cláusula",
                              yaxis=dict(range=[0, 105], title="%"), margin=dict(l=10, r=10, t=50, b=10),
                              legend=dict(orientation="h", y=1.15))
            st.plotly_chart(fig, width="stretch", key="h_bar")
            fig = go.Figure(go.Scatter(x=[f"{r['fecha']}<br>{r['codigo']}" for r in sel_rows],
                                       y=[r["resumen"][std].get("pct") for r in sel_rows], mode="lines+markers+text",
                                       text=[pct_txt(r["resumen"][std].get("pct")) for r in sel_rows],
                                       textposition="top center", line=dict(color=D.STANDARDS[std]["color"], width=3)))
            fig.update_layout(height=300, template="plotly_white", title="Evolución del cumplimiento general",
                              yaxis=dict(range=[0, 110], title="%"), margin=dict(l=10, r=10, t=50, b=10))
            st.plotly_chart(fig, width="stretch", key="h_line")
        else:
            st.caption("Seleccione auditorías que incluyan la norma elegida.")

    st.markdown('<div class="section-title">Respaldo e importación</div>', unsafe_allow_html=True)
    st.caption("En Streamlit Community Cloud el almacenamiento local se reinicia cuando la app se suspende o se "
               "actualiza. Descargue periódicamente el respaldo completo y vuelva a importarlo cuando lo necesite.")
    c1, c2 = st.columns(2)
    with c1:
        if rows:
            st.download_button("⬇️ Descargar respaldo completo (JSON)", S.export_all(),
                               file_name=f"respaldo_auditorias_{dt.date.today():%Y%m%d}.json",
                               mime="application/json", width="stretch")
    with c2:
        up = st.file_uploader("Importar respaldo o auditoría (JSON)", type=["json"], key=K("h_imp"))
        if up and st.button("Importar", type="primary"):
            try:
                n = S.import_json(up.getvalue().decode("utf-8"))
                flash(f"Se importaron {n} auditoría(s).")
            except Exception as e:  # archivo inválido
                flash(f"No se pudo importar el archivo: {e}", "error")
            st.rerun()


# ============================================================== main
_Q_FIELDS = {"sc": "score", "h": "hallazgo", "jna": "justificacion_na", "j": "justificacion", "ev": "evidencia",
             "ob": "observaciones", "doc": "documentos", "cod": "codigos", "resp": "responsable"}


def sync_widgets():
    """Copia al modelo los valores recién editados antes de calcular indicadores,
    para que los porcentajes y estados se actualicen de inmediato."""
    pre = f"w{ss.nonce}_"
    for qid in D.QUESTION_INDEX:
        for short, field in _Q_FIELDS.items():
            key = f"{pre}{short}_{qid}"
            if key in ss:
                A["respuestas"].setdefault(qid, M.empty_resp())[field] = ss[key]
    for section, fields in (("empresa", M.EMPRESA_FIELDS), ("auditor", M.AUDITOR_FIELDS)):
        for f in fields:
            key = f"{pre}{section}_{f}"
            if key in ss and isinstance(ss[key], str):
                A[section][f] = ss[key]


sync_widgets()
sidebar()
if ss.flash:
    msg, kind = ss.flash
    getattr(st, {"success": "success", "info": "info", "error": "error"}.get(kind, "info"))(msg)
    ss.flash = None

{
    PAGES[0]: page_dashboard, PAGES[1]: page_general, PAGES[2]: page_select, PAGES[3]: page_checklist,
    PAGES[4]: page_results, PAGES[5]: page_actions, PAGES[6]: page_reports, PAGES[7]: page_history,
}[ss.page]()

# Guardado al final de la ejecución, cuando todos los widgets ya escribieron sus valores
if ss.do_save or (ss.autosave and A.get("id")):
    manual = ss.do_save
    ss.do_save = False
    try:
        S.save_audit(A)
        if manual:
            st.toast(f"Auditoría guardada (registro N.º {A['id']}).", icon="💾")
    except Exception as e:
        st.toast(f"No se pudo guardar: {e}", icon="⚠️")
