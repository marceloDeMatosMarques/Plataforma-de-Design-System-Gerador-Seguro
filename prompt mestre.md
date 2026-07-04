# PROJETO: PDGS - Plataforma de Design System Gerador Seguro

Você é um arquiteto de software sênior especializado em Python/Django, Design Systems e Atomic Design. Vamos criar uma plataforma completa que gera Design Systems seguros e consistentes para desenvolvimento com IA.

---

## 🎯 OBJETIVO DO PROJETO

Criar uma aplicação Django que:
1. **Analisa e converte** templates Bootstrap/Tailwind para Design System padronizado
2. **Gera estrutura Atomic Design** completa e organizada
3. **Cria agentes especializados** para cada área do projeto
4. **Exporta projetos** em Node.js ou Python prontos para uso
5. **Mantém consistência** para que AIs não se percam durante desenvolvimento

---

## 🏗️ ARQUITETURA DO SISTEMA

### **Stack Tecnológica**
- **Backend:** Python 3.11+ com Django 5.0+
- **Frontend Admin:** Django Admin customizado + Tailwind CSS
- **Banco de Dados:** SQLite (local) ou PostgreSQL (produção)
- **IA Integration:** Anthropic Claude API, OpenAI API (opcional)
- **Template Engine:** Jinja2
- **Processamento:** BeautifulSoup4, Parsel (análise HTML/CSS)

### **Estrutura de Diretórios**

```
pdgs/
├── manage.py
├── requirements.txt
├── .env.example
│
├── config/                          # Configurações Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── core/                            # App principal
│   ├── models.py                    # Modelos de dados
│   ├── views.py
│   ├── urls.py
│   ├── admin.py                     # Admin customizado
│   └── forms.py
│
├── design_system/                   # App de Design Systems
│   ├── models.py
│   │   ├── DesignSystem            # Modelo principal
│   │   ├── ColorPalette
│   │   ├── Typography
│   │   ├── Spacing
│   │   └── Component
│   ├── services/
│   │   ├── analyzer.py             # Analisa templates existentes
│   │   ├── converter.py            # Converte Bootstrap → Tailwind
│   │   ├── generator.py            # Gera Design System
│   │   └── exporter.py             # Exporta projeto final
│   └── templates/
│       └── design_system/
│
├── agents/                          # Sistema de Agentes IA
│   ├── models.py
│   │   ├── Agent                   # Modelo base de agente
│   │   ├── DesignAgent             # Especialista em design
│   │   ├── ComponentAgent          # Especialista em componentes
│   │   ├── LayoutAgent             # Especialista em layouts
│   │   └── AccessibilityAgent      # Especialista em a11y
│   ├── services/
│   │   ├── agent_manager.py        # Gerencia agentes
│   │   ├── prompt_builder.py       # Constrói prompts seguros
│   │   └── validator.py            # Valida outputs dos agentes
│   └── prompts/                    # Templates de prompts
│       ├── design_agent.txt
│       ├── component_agent.txt
│       └── layout_agent.txt
│
├── projects/                        # App de Projetos
│   ├── models.py
│   │   ├── Project                 # Projeto do usuário
│   │   ├── ProjectType             # Tipo de serviço
│   │   └── ProjectExport           # Histórico de exports
│   ├── services/
│   │   ├── project_builder.py      # Monta estrutura do projeto
│   │   ├── node_exporter.py        # Exporta para Node.js
│   │   └── python_exporter.py      # Exporta para Python
│   └── templates/
│       └── projects/
│
├── templates_library/               # Biblioteca de Templates
│   ├── bootstrap/                  # Templates Bootstrap
│   │   ├── dashboard/
│   │   ├── landing/
│   │   └── ecommerce/
│   └── tailwind/                   # Templates Tailwind
│       ├── dashboard/
│       ├── landing/
│       └── saas/
│
├── exports/                         # Projetos exportados
│   └── [project_name]/
│       ├── design-system.json
│       ├── components/
│       └── pages/
│
└── static/
    └── admin/                      # Customizações do admin
```

---

## 📊 MODELOS DE DADOS (models.py)

### **1. DesignSystem (design_system/models.py)**

```python
from django.db import models
from django.contrib.postgres.fields import JSONField
import uuid

class DesignSystem(models.Model):
    """
    Design System completo seguindo padrões Atomic Design
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    version = models.CharField(max_length=20, default='1.0.0')
    
    # Configurações de cores
    color_palette = models.JSONField(default=dict, help_text="Paleta de cores completa")
    
    # Tipografia
    typography = models.JSONField(default=dict, help_text="Configurações de fontes e tamanhos")
    
    # Espaçamentos
    spacing = models.JSONField(default=dict, help_text="Escala de espaçamentos")
    
    # Componentes
    components = models.JSONField(default=list, help_text="Lista de componentes disponíveis")
    
    # Metadados
    framework = models.CharField(
        max_length=50,
        choices=[('tailwind', 'Tailwind CSS'), ('bootstrap', 'Bootstrap')],
        default='tailwind'
    )
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Referências de mercado
    market_references = models.JSONField(
        default=list,
        help_text="URLs de referências visuais do mercado"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Design System'
        verbose_name_plural = 'Design Systems'
    
    def __str__(self):
        return f"{self.name} v{self.version}"
    
    def export_config(self):
        """Exporta configuração para tailwind.config.js"""
        return {
            'theme': {
                'extend': {
                    'colors': self.color_palette,
                    'fontFamily': self.typography.get('families', {}),
                    'fontSize': self.typography.get('sizes', {}),
                    'spacing': self.spacing,
                }
            }
        }


class Component(models.Model):
    """
    Componente individual do Design System
    """
    ATOMIC_LEVELS = [
        ('atom', 'Atom'),
        ('molecule', 'Molecule'),
        ('organism', 'Organism'),
        ('template', 'Template'),
        ('page', 'Page'),
    ]
    
    design_system = models.ForeignKey(DesignSystem, on_delete=models.CASCADE, related_name='component_set')
    name = models.CharField(max_length=100)
    atomic_level = models.CharField(max_length=20, choices=ATOMIC_LEVELS)
    code = models.TextField(help_text="Código do componente")
    props = models.JSONField(default=dict, help_text="Props e variantes")
    dependencies = models.ManyToManyField('self', blank=True, symmetrical=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['atomic_level', 'name']
        unique_together = ['design_system', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.get_atomic_level_display()})"
```

### **2. Agent (agents/models.py)**

```python
class Agent(models.Model):
    """
    Agente IA especializado em uma área específica
    """
    SPECIALTIES = [
        ('design', 'Design System Specialist'),
        ('component', 'Component Builder'),
        ('layout', 'Layout Architect'),
        ('accessibility', 'Accessibility Expert'),
        ('performance', 'Performance Optimizer'),
    ]
    
    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=50, choices=SPECIALTIES)
    system_prompt = models.TextField(help_text="Prompt base do agente")
    
    # Configurações
    model = models.CharField(max_length=50, default='claude-3-5-sonnet-20241022')
    temperature = models.FloatField(default=0.7)
    max_tokens = models.IntegerField(default=4000)
    
    # Estatísticas
    total_requests = models.IntegerField(default=0)
    success_rate = models.FloatField(default=0.0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_specialty_display()})"
    
    def execute(self, task, context):
        """Executa tarefa com contexto do Design System"""
        # Implementação da chamada à API
        pass


class AgentTask(models.Model):
    """
    Tarefa executada por um agente
    """
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE)
    project = models.ForeignKey('projects.Project', on_delete=models.CASCADE)
    
    task_type = models.CharField(max_length=100)
    input_data = models.JSONField()
    output_data = models.JSONField(null=True, blank=True)
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    
    error_message = models.TextField(blank=True)
    
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
```

### **3. Project (projects/models.py)**

```python
class ProjectType(models.Model):
    """
    Tipo de projeto/serviço
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, blank=True)
    
    # Componentes necessários
    required_components = models.JSONField(
        default=list,
        help_text="Lista de componentes obrigatórios"
    )
    
    # Páginas padrão
    default_pages = models.JSONField(
        default=list,
        help_text="Páginas que devem ser criadas"
    )
    
    def __str__(self):
        return self.name


class Project(models.Model):
    """
    Projeto do usuário
    """
    TECH_STACKS = [
        ('nextjs', 'Next.js + React'),
        ('react', 'React + Vite'),
        ('django', 'Django + Jinja2'),
        ('flask', 'Flask + Jinja2'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    
    # Configurações
    project_type = models.ForeignKey(ProjectType, on_delete=models.PROTECT)
    design_system = models.ForeignKey(DesignSystem, on_delete=models.PROTECT)
    tech_stack = models.CharField(max_length=50, choices=TECH_STACKS)
    
    # Estrutura
    pages = models.JSONField(default=list, help_text="Páginas do projeto")
    custom_components = models.JSONField(default=list, help_text="Componentes customizados")
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('generating', 'Generating'),
            ('ready', 'Ready'),
            ('exported', 'Exported'),
        ],
        default='draft'
    )
    
    # Metadados
    export_path = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def generate(self):
        """Gera o projeto completo usando agentes"""
        # Implementação do processo de geração
        pass
```

---

## 🤖 SISTEMA DE AGENTES (agents/services/)

### **agent_manager.py**

```python
from typing import Dict, List, Any
from ..models import Agent, AgentTask
from .prompt_builder import PromptBuilder
import anthropic
import os

class AgentManager:
    """
    Gerencia execução de agentes especializados
    """
    
    def __init__(self, design_system):
        self.design_system = design_system
        self.client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        self.prompt_builder = PromptBuilder(design_system)
    
    def execute_design_analysis(self, template_html: str) -> Dict:
        """
        Agente analisa template e extrai Design System
        """
        agent = Agent.objects.get(specialty='design', is_active=True)
        
        prompt = self.prompt_builder.build_design_analysis_prompt(template_html)
        
        response = self.client.messages.create(
            model=agent.model,
            max_tokens=agent.max_tokens,
            temperature=agent.temperature,
            system=agent.system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Parse response e retorna estrutura
        return self._parse_design_system_response(response.content[0].text)
    
    def generate_component(self, component_spec: Dict, atomic_level: str) -> str:
        """
        Agente gera componente seguindo Design System
        """
        agent = Agent.objects.get(specialty='component', is_active=True)
        
        prompt = self.prompt_builder.build_component_prompt(
            component_spec,
            atomic_level,
            self.design_system
        )
        
        response = self.client.messages.create(
            model=agent.model,
            max_tokens=agent.max_tokens,
            temperature=agent.temperature,
            system=agent.system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return response.content[0].text
    
    def validate_component(self, component_code: str) -> Dict:
        """
        Valida se componente segue Design System
        """
        # Implementação de validação
        violations = []
        
        # Verifica cores
        if not self._validate_colors(component_code):
            violations.append("Cores fora do Design System detectadas")
        
        # Verifica espaçamentos
        if not self._validate_spacing(component_code):
            violations.append("Espaçamentos não padronizados detectados")
        
        return {
            'is_valid': len(violations) == 0,
            'violations': violations
        }
    
    def _validate_colors(self, code: str) -> bool:
        """Valida se apenas cores do DS são usadas"""
        allowed_colors = self.design_system.color_palette.keys()
        # Implementação de regex para detectar cores
        return True
    
    def _validate_spacing(self, code: str) -> bool:
        """Valida se apenas espaçamentos do DS são usados"""
        allowed_spacing = self.design_system.spacing.keys()
        # Implementação de validação
        return True
```

### **prompt_builder.py**

```python
class PromptBuilder:
    """
    Constrói prompts seguros para agentes
    """
    
    def __init__(self, design_system):
        self.ds = design_system
    
    def build_design_analysis_prompt(self, html: str) -> str:
        """
        Prompt para análise de template
        """
        return f"""
Você é um especialista em Design Systems. Analise este template HTML e extraia um Design System completo.

## TEMPLATE HTML
```html
{html[:5000]}  # Limita tamanho
```

## TAREFA
Extraia e retorne em JSON:

1. **Paleta de Cores**
   - Identifique cores primárias, secundárias e neutras
   - Agrupe em escalas (50-900)
   - Formato: {{"primary": {{"500": "#3b82f6"}}, ...}}

2. **Tipografia**
   - Fontes usadas
   - Tamanhos de texto
   - Pesos e estilos
   - Formato: {{"families": {{"sans": "Inter"}}, "sizes": {{"base": "1rem"}}}}

3. **Espaçamentos**
   - Margens e paddings usados
   - Crie escala consistente
   - Formato: {{"sm": "1rem", "md": "1.5rem", ...}}

4. **Componentes Identificados**
   - Liste todos os componentes encontrados
   - Classifique em: atoms, molecules, organisms
   - Formato: [{{"name": "Button", "level": "atom"}}, ...]

## REGRAS
- Seja consistente e sistemático
- Agrupe valores similares
- Crie escalas harmônicas
- Retorne APENAS JSON válido

## FORMATO DE RESPOSTA
```json
{{
  "colors": {{}},
  "typography": {{}},
  "spacing": {{}},
  "components": []
}}
```
"""
    
    def build_component_prompt(self, spec: Dict, level: str, ds) -> str:
        """
        Prompt para geração de componente
        """
        return f"""
Você é um especialista em componentes React/Tailwind. Crie um componente seguindo ESTRITAMENTE este Design System.

## DESIGN SYSTEM (NÃO DESVIE DISSO)
```json
{{
  "colors": {ds.color_palette},
  "typography": {ds.typography},
  "spacing": {ds.spacing}
}}
```

## ESPECIFICAÇÃO DO COMPONENTE
- Nome: {spec.get('name')}
- Nível Atomic: {level}
- Variantes: {spec.get('variants', [])}
- Props: {spec.get('props', {})}

## REGRAS OBRIGATÓRIAS
1. Use APENAS cores do Design System (ex: bg-primary-500, text-secondary-600)
2. Use APENAS espaçamentos definidos (ex: p-sm, m-md, gap-lg)
3. Use APENAS tamanhos de fonte definidos (ex: text-base, text-lg)
4. Inclua todos os estados: default, hover, active, disabled, focus
5. Seja responsivo: mobile-first com breakpoints sm:, md:, lg:
6. Inclua acessibilidade: ARIA labels, keyboard navigation
7. TypeScript types completos
8. Documentação JSDoc

## FORMATO DE RESPOSTA
Retorne APENAS o código do componente, sem explicações.

```tsx
// Seu código aqui
```
"""
    
    def build_validation_prompt(self, code: str, ds) -> str:
        """
        Prompt para validação de código
        """
        return f"""
Você é um auditor de Design System. Valide se este código segue ESTRITAMENTE o Design System.

## DESIGN SYSTEM
```json
{{
  "colors": {ds.color_palette},
  "spacing": {ds.spacing},
  "typography": {ds.typography}
}}
```

## CÓDIGO PARA VALIDAR
```
{code}
```

## TAREFA
Identifique TODAS as violações:

1. Cores não autorizadas (ex: bg-blue-500 se não está no DS)
2. Espaçamentos arbitrários (ex: p-[20px], m-[1.5rem])
3. Tamanhos de fonte não padronizados
4. Classes Tailwind não relacionadas ao DS

## FORMATO DE RESPOSTA
```json
{{
  "is_valid": true/false,
  "violations": [
    {{
      "type": "color|spacing|typography",
      "line": 10,
      "found": "bg-blue-500",
      "should_be": "bg-primary-500",
      "message": "Cor não autorizada detectada"
    }}
  ],
  "suggestions": []
}}
```
"""
```

---

## 🔧 SERVIÇOS PRINCIPAIS (design_system/services/)

### **analyzer.py**

```python
from bs4 import BeautifulSoup
import re
from collections import Counter
from typing import Dict, List

class TemplateAnalyzer:
    """
    Analisa templates Bootstrap/Tailwind e extrai padrões
    """
    
    def __init__(self, html_content: str):
        self.soup = BeautifulSoup(html_content, 'html.parser')
        self.classes = self._extract_all_classes()
    
    def _extract_all_classes(self) -> List[str]:
        """Extrai todas as classes CSS do HTML"""
        classes = []
        for element in self.soup.find_all(class_=True):
            classes.extend(element.get('class', []))
        return classes
    
    def analyze_colors(self) -> Dict:
        """
        Analisa cores usadas (Tailwind ou Bootstrap)
        """
        color_pattern = r'(bg|text|border)-(primary|secondary|success|danger|warning|info|light|dark|blue|red|green|yellow|purple|pink|indigo|gray)-?(\d{2,3})?'
        
        color_classes = [c for c in self.classes if re.match(color_pattern, c)]
        color_counts = Counter(color_classes)
        
        # Agrupa por tipo
        colors = {
            'primary': [],
            'secondary': [],
            'neutral': [],
            'semantic': []
        }
        
        for color_class, count in color_counts.most_common():
            # Lógica de categorização
            if 'primary' in color_class or 'blue' in color_class:
                colors['primary'].append(color_class)
            elif 'secondary' in color_class or 'purple' in color_class:
                colors['secondary'].append(color_class)
            # ... mais categorizações
        
        return colors
    
    def analyze_spacing(self) -> Dict:
        """
        Analisa espaçamentos usados
        """
        spacing_pattern = r'(p|m|gap|space)([tblrxy])?-(\d+|auto|px)'
        
        spacing_classes = [c for c in self.classes if re.match(spacing_pattern, c)]
        spacing_counts = Counter(spacing_classes)
        
        # Cria escala baseada nos mais usados
        scale = {}
        for spacing, count in spacing_counts.most_common(10):
            # Extrai valor numérico
            match = re.search(r'-(\d+)', spacing)
            if match:
                value = int(match.group(1))
                scale[f"spacing-{value}"] = f"{value * 0.25}rem"
        
        return scale
    
    def analyze_typography(self) -> Dict:
        """
        Analisa tipografia usada
        """
        # Extrai fontes do HTML
        fonts = set()
        for style in self.soup.find_all('style'):
            font_matches = re.findall(r'font-family:\s*([^;]+)', style.string or '')
            fonts.update(font_matches)
        
        # Analisa tamanhos de texto
        text_classes = [c for c in self.classes if c.startswith('text-')]
        size_classes = [c for c in text_classes if any(s in c for s in ['xs', 'sm', 'base', 'lg', 'xl', '2xl', '3xl', '4xl'])]
        
        return {
            'families': list(fonts),
            'sizes': Counter(size_classes)
        }
    
    def identify_components(self) -> List[Dict]:
        """
        Identifica componentes no template
        """
        components = []
        
        # Identifica botões
        buttons = self.soup.find_all(['button', 'a'], class_=re.compile(r'btn|button'))
        if buttons:
            components.append({
                'name': 'Button',
                'level': 'atom',
                'count': len(buttons),
                'variants': self._extract_variants(buttons)
            })
        
        # Identifica cards
        cards = self.soup.find_all(class_=re.compile(r'card'))
        if cards:
            components.append({
                'name': 'Card',
                'level': 'molecule',
                'count': len(cards)
            })
        
        # Identifica navbars
        navbars = self.soup.find_all(['nav', 'header'], class_=re.compile(r'nav|header'))
        if navbars:
            components.append({
                'name': 'Navbar',
                'level': 'organism',
                'count': len(navbars)
            })
        
        # ... mais componentes
        
        return components
    
    def _extract_variants(self, elements) -> List[str]:
        """Extrai variantes de componentes"""
        variants = set()
        for el in elements:
            classes = el.get('class', [])
            for cls in classes:
                if any(v in cls for v in ['primary', 'secondary', 'outline', 'ghost', 'danger']):
                    variants.add(cls)
        return list(variants)
    
    def generate_design_system(self) -> Dict:
        """
        Gera Design System completo baseado na análise
        """
        return {
            'colors': self.analyze_colors(),
            'spacing': self.analyze_spacing(),
            'typography': self.analyze_typography(),
            'components': self.identify_components()
        }
```

### **converter.py**

```python
class BootstrapToTailwindConverter:
    """
    Converte classes Bootstrap para Tailwind
    """
    
    MAPPING = {
        # Layout
        'container': 'max-w-7xl mx-auto px-4',
        'container-fluid': 'w-full px-4',
        'row': 'flex flex-wrap',
        'col': 'flex-1',
        'col-md-6': 'md:w-1/2',
        'col-lg-4': 'lg:w-1/3',
        
        # Buttons
        'btn': 'px-4 py-2 rounded font-semibold transition-colors',
        'btn-primary': 'bg-primary-500 text-white hover:bg-primary-600',
        'btn-secondary': 'bg-secondary-500 text-white hover:bg-secondary-600',
        'btn-outline-primary': 'border-2 border-primary-500 text-primary-500 hover:bg-primary-50',
        'btn-lg': 'px-6 py-3 text-lg',
        'btn-sm': 'px-3 py-1.5 text-sm',
        
        # Typography
        'h1': 'text-4xl font-bold',
        'h2': 'text-3xl font-bold',
        'h3': 'text-2xl font-semibold',
        'lead': 'text-lg text-neutral-600',
        'text-muted': 'text-neutral-500',
        
        # Spacing
        'mt-3': 'mt-4',
        'mb-3': 'mb-4',
        'p-3': 'p-4',
        'mx-auto': 'mx-auto',
        
        # Colors
        'bg-primary': 'bg-primary-500',
        'text-primary': 'text-primary-500',
        'border-primary': 'border-primary-500',
        
        # Display
        'd-flex': 'flex',
        'd-none': 'hidden',
        'd-block': 'block',
        'justify-content-center': 'justify-center',
        'align-items-center': 'items-center',
        
        # Cards
        'card': 'bg-white rounded-lg shadow-md overflow-hidden',
        'card-body': 'p-6',
        'card-title': 'text-xl font-semibold mb-2',
        'card-text': 'text-neutral-600',
        
        # Forms
        'form-control': 'w-full px-4 py-2 border-2 border-neutral-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500',
        'form-label': 'block text-sm font-medium text-neutral-700 mb-1',
        'form-group': 'mb-4',
    }
    
    def convert(self, html: str) -> str:
        """
        Converte HTML Bootstrap para Tailwind
        """
        soup = BeautifulSoup(html, 'html.parser')
        
        for element in soup.find_all(class_=True):
            original_classes = element.get('class', [])
            new_classes = []
            
            for cls in original_classes:
                if cls in self.MAPPING:
                    # Substitui por equivalente Tailwind
                    new_classes.extend(self.MAPPING[cls].split())
                else:
                    # Mantém classe se não houver mapeamento
                    new_classes.append(cls)
            
            element['class'] = new_classes
        
        return str(soup)
    
    def convert_file(self, input_path: str, output_path: str):
        """
        Converte arquivo HTML completo
        """
        with open(input_path, 'r', encoding='utf-8') as f:
            html = f.read()
        
        converted = self.convert(html)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(converted)
```

### **exporter.py**

```python
import os
import json
from pathlib import Path
import shutil

class ProjectExporter:
    """
    Exporta projeto completo em Node.js ou Python
    """
    
    def __init__(self, project):
        self.project = project
        self.ds = project.design_system
        self.export_path = Path(f"exports/{project.slug}")
    
    def export_nextjs(self):
        """
        Exporta projeto Next.js completo
        """
        # Cria estrutura
        self._create_nextjs_structure()
        
        # Gera arquivos de configuração
        self._generate_nextjs_config()
        self._generate_tailwind_config()
        self._generate_package_json()
        
        # Gera componentes
        self._export_components()
        
        # Gera páginas
        self._export_pages()
        
        # Cria README
        self._generate_readme()
        
        return str(self.export_path)
    
    def _create_nextjs_structure(self):
        """Cria estrutura de pastas Next.js"""
        folders = [
            'src/components/atoms',
            'src/components/molecules',
            'src/components/organisms',
            'src/components/templates',
            'src/app',
            'src/styles',
            'public',
            'docs'
        ]
        
        for folder in folders:
            (self.export_path / folder).mkdir(parents=True, exist_ok=True)
    
    def _generate_tailwind_config(self):
        """Gera tailwind.config.js"""
        config = {
            'content': [
                './src/**/*.{js,ts,jsx,tsx,mdx}',
            ],
            'theme': {
                'extend': self.ds.export_config()['theme']['extend']
            },
            'plugins': []
        }
        
        config_path = self.export_path / 'tailwind.config.js'
        with open(config_path, 'w') as f:
            f.write(f"module.exports = {json.dumps(config, indent=2)}")
    
    def _generate_package_json(self):
        """Gera package.json"""
        package = {
            'name': self.project.slug,
            'version': '1.0.0',
            'description': self.project.description,
            'scripts': {
                'dev': 'next dev',
                'build': 'next build',
                'start': 'next start',
                'lint': 'next lint'
            },
            'dependencies': {
                'next': '^14.0.0',
                'react': '^18.2.0',
                'react-dom': '^18.2.0',
            },
            'devDependencies': {
                'tailwindcss': '^3.4.0',
                'autoprefixer': '^10.4.0',
                'postcss': '^8.4.0',
                '@types/react': '^18.2.0',
                'typescript': '^5.0.0'
            }
        }
        
        package_path = self.export_path / 'package.json'
        with open(package_path, 'w') as f:
            json.dump(package, f, indent=2)
    
    def _export_components(self):
        """Exporta todos os componentes"""
        components = self.ds.component_set.all()
        
        for component in components:
            level_folder = self.export_path / f'src/components/{component.atomic_level}s'
            component_file = level_folder / f'{component.name}.tsx'
            
            with open(component_file, 'w') as f:
                f.write(component.code)
    
    def _generate_readme(self):
        """Gera README.md com documentação"""
        readme = f"""# {self.project.name}

{self.project.description}

## Design System

Este projeto foi gerado pelo PDGS (Plataforma de Design System Gerador Seguro).

### Paleta de Cores

```json
{json.dumps(self.ds.color_palette, indent=2)}
```

### Componentes Disponíveis

#### Atoms
{self._list_components('atom')}

#### Molecules
{self._list_components('molecule')}

#### Organisms
{self._list_components('organism')}

## Como Usar

```bash
# Instalar dependências
npm install

# Rodar em desenvolvimento
npm run dev

# Build para produção
npm run build
```

## Estrutura

```
src/
├── components/
│   ├── atoms/       # Componentes básicos
│   ├── molecules/   # Combinações de atoms
│   └── organisms/   # Seções completas
├── app/             # Páginas Next.js
└── styles/          # Estilos globais
```

## Desenvolvido com PDGS
Gerado em: {self.project.created_at.strftime('%Y-%m-%d')}
Design System: {self.ds.name} v{self.ds.version}
"""
        
        readme_path = self.export_path / 'README.md'
        with open(readme_path, 'w') as f:
            f.write(readme)
    
    def _list_components(self, level: str) -> str:
        """Lista componentes de um nível"""
        components = self.ds.component_set.filter(atomic_level=level)
        return '\n'.join([f"- {c.name}" for c in components])
```

---

## 🎨 INTERFACE ADMIN (core/admin.py)

```python
from django.contrib import admin
from django.utils.html import format_html
from .models import DesignSystem, Component, Project, Agent

@admin.register(DesignSystem)
class DesignSystemAdmin(admin.ModelAdmin):
    list_display = ['name', 'version', 'framework', 'component_count', 'is_public', 'created_at']
    list_filter = ['framework', 'is_public', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'preview_colors']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('name', 'description', 'version', 'framework', 'is_public')
        }),
        ('Configurações de Design', {
            'fields': ('color_palette', 'typography', 'spacing', 'preview_colors'),
            'classes': ('wide',)
        }),
        ('Referências', {
            'fields': ('market_references',),
        }),
        ('Metadados', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def component_count(self, obj):
        return obj.component_set.count()
    component_count.short_description = 'Componentes'
    
    def preview_colors(self, obj):
        """Mostra preview visual das cores"""
        html = '<div style="display: flex; gap: 10px;">'
        for color_name, shades in obj.color_palette.items():
            if isinstance(shades, dict):
                main_color = shades.get('500', list(shades.values())[0])
            else:
                main_color = shades
            html += f'<div style="width: 50px; height: 50px; background: {main_color}; border-radius: 4px; border: 1px solid #ccc;" title="{color_name}"></div>'
        html += '</div>'
        return format_html(html)
    preview_colors.short_description = 'Preview de Cores'


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'project_type', 'tech_stack', 'status', 'created_at', 'actions_column']
    list_filter = ['status', 'tech_stack', 'project_type', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Informações do Projeto', {
            'fields': ('name', 'slug', 'description', 'project_type')
        }),
        ('Configurações Técnicas', {
            'fields': ('design_system', 'tech_stack')
        }),
        ('Estrutura', {
            'fields': ('pages', 'custom_components'),
            'classes': ('wide',)
        }),
        ('Status', {
            'fields': ('status', 'export_path')
        }),
    )
    
    def actions_column(self, obj):
        """Botões de ação"""
        if obj.status == 'ready':
            return format_html(
                '<a class="button" href="/admin/projects/project/{}/export/">Exportar</a>',
                obj.id
            )
        elif obj.status == 'draft':
            return format_html(
                '<a class="button" href="/admin/projects/project/{}/generate/">Gerar</a>',
                obj.id
            )
        return '-'
    actions_column.short_description = 'Ações'
```

---

## 📝 VIEWS E URLS (core/views.py)

```python
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from .models import Project, DesignSystem, ProjectType
from design_system.services.analyzer import TemplateAnalyzer
from design_system.services.exporter import ProjectExporter
from agents.services.agent_manager import AgentManager

def create_project(request):
    """
    View para criar novo projeto
    """
    if request.method == 'POST':
        # Cria projeto
        project = Project.objects.create(
            name=request.POST['name'],
            description=request.POST['description'],
            project_type_id=request.POST['project_type'],
            design_system_id=request.POST['design_system'],
            tech_stack=request.POST['tech_stack']
        )
        
        messages.success(request, f'Projeto {project.name} criado com sucesso!')
        return redirect('admin:projects_project_change', project.id)
    
    context = {
        'project_types': ProjectType.objects.all(),
        'design_systems': DesignSystem.objects.filter(is_public=True)
    }
    return render(request, 'projects/create.html', context)


def generate_project(request, project_id):
    """
    Gera projeto usando agentes IA
    """
    project = get_object_or_404(Project, id=project_id)
    
    if project.status != 'draft':
        messages.error(request, 'Projeto já foi gerado.')
        return redirect('admin:projects_project_change', project.id)
    
    # Atualiza status
    project.status = 'generating'
    project.save()
    
    try:
        # Inicializa agentes
        agent_manager = AgentManager(project.design_system)
        
        # Gera componentes necessários
        for component_spec in project.project_type.required_components:
            code = agent_manager.generate_component(
                component_spec,
                component_spec['atomic_level']
            )
            
            # Valida código
            validation = agent_manager.validate_component(code)
            if not validation['is_valid']:
                messages.warning(
                    request,
                    f"Componente {component_spec['name']} teve violações: {validation['violations']}"
                )
            
            # Salva componente
            Component.objects.create(
                design_system=project.design_system,
                name=component_spec['name'],
                atomic_level=component_spec['atomic_level'],
                code=code
            )
        
        # Marca como pronto
        project.status = 'ready'
        project.save()
        
        messages.success(request, 'Projeto gerado com sucesso!')
        
    except Exception as e:
        project.status = 'draft'
        project.save()
        messages.error(request, f'Erro ao gerar projeto: {str(e)}')
    
    return redirect('admin:projects_project_change', project.id)


def export_project(request, project_id):
    """
    Exporta projeto para código
    """
    project = get_object_or_404(Project, id=project_id)
    
    if project.status != 'ready':
        messages.error(request, 'Projeto precisa estar pronto para exportar.')
        return redirect('admin:projects_project_change', project.id)
    
    try:
        exporter = ProjectExporter(project)
        
        if project.tech_stack in ['nextjs', 'react']:
            export_path = exporter.export_nextjs()
        elif project.tech_stack in ['django', 'flask']:
            export_path = exporter.export_python()
        
        project.export_path = export_path
        project.status = 'exported'
        project.save()
        
        messages.success(request, f'Projeto exportado para: {export_path}')
        
    except Exception as e:
        messages.error(request, f'Erro ao exportar: {str(e)}')
    
    return redirect('admin:projects_project_change', project.id)


def analyze_template(request):
    """
    API para analisar template e extrair Design System
    """
    if request.method == 'POST':
        html_content = request.POST.get('html', '')
        
        analyzer = TemplateAnalyzer(html_content)
        design_system_data = analyzer.generate_design_system()
        
        return JsonResponse(design_system_data)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)
```

---

## ⚙️ CONFIGURAÇÃO (requirements.txt)

```txt
Django==5.0.1
anthropic==0.18.1
openai==1.12.0
beautifulsoup4==4.12.3
lxml==5.1.0
python-dotenv==1.0.1
Pillow==10.2.0
psycopg2-binary==2.9.9
django-environ==0.11.2
django-extensions==3.2.3
```

---

## 🚀 COMANDOS DE SETUP

```bash
# 1. Criar projeto
django-admin startproject config .

# 2. Criar apps
python manage.py startapp core
python manage.py startapp design_system
python manage.py startapp agents
python manage.py startapp projects

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar .env
echo "ANTHROPIC_API_KEY=your_key_here" > .env
echo "SECRET_KEY=your_django_secret" >> .env

# 5. Migrations
python manage.py makemigrations
python manage.py migrate

# 6. Criar superuser
python manage.py createsuperuser

# 7. Popular dados iniciais
python manage.py loaddata initial_data.json

# 8. Rodar servidor
python manage.py runserver
```

---

## 📋 DADOS INICIAIS (initial_data.json)

```json
[
  {
    "model": "agents.agent",
    "pk": 1,
    "fields": {
      "name": "Design System Analyst",
      "specialty": "design",
      "system_prompt": "Você é um especialista em Design Systems. Analise templates e extraia padrões consistentes de cores, tipografia e espaçamentos. Seja sistemático e crie escalas harmônicas.",
      "model": "claude-3-5-sonnet-20241022",
      "temperature": 0.3,
      "is_active": true
    }
  },
  {
    "model": "agents.agent",
    "pk": 2,
    "fields": {
      "name": "Component Builder",
      "specialty": "component",
      "system_prompt": "Você é um especialista em criar componentes React/Tailwind seguindo Design Systems. Siga ESTRITAMENTE as cores, espaçamentos e tipografia fornecidos. Nunca invente valores fora do sistema.",
      "model": "claude-3-5-sonnet-20241022",
      "temperature": 0.5,
      "is_active": true
    }
  },
  {
    "model": "projects.projecttype",
    "pk": 1,
    "fields": {
      "name": "Dashboard Admin",
      "description": "Dashboard administrativo completo com tabelas, gráficos e formulários",
      "required_components": [
        {"name": "Button", "atomic_level": "atom"},
        {"name": "Input", "atomic_level": "atom"},
        {"name": "Table", "atomic_level": "molecule"},
        {"name": "Sidebar", "atomic_level": "organism"},
        {"name": "Navbar", "atomic_level": "organism"}
      ],
      "default_pages": ["Dashboard", "Users", "Settings", "Profile", "Login"]
    }
  },
  {
    "model": "projects.projecttype",
    "pk": 2,
    "fields": {
      "name": "Landing Page",
      "description": "Landing page moderna com hero, features e CTA",
      "required_components": [
        {"name": "Button", "atomic_level": "atom"},
        {"name": "Card", "atomic_level": "molecule"},
        {"name": "Hero", "atomic_level": "organism"},
        {"name": "Features", "atomic_level": "organism"},
        {"name": "Footer", "atomic_level": "organism"}
      ],
      "default_pages": ["Home", "About", "Pricing", "Contact"]
    }
  }
]
```

---

## 🎯 PRÓXIMOS PASSOS

1. **Você quer que eu gere o projeto completo agora?**
   - Todos os arquivos Python
   - Configurações Django
   - Templates HTML do admin
   - Scripts de setup

2. **Ou prefere que eu detalhe mais alguma parte específica?**
   - Sistema de agentes
   - Conversão Bootstrap → Tailwind
   - Exportação de projetos
   - Interface do usuário

**Me diga e eu gero tudo organizado para você começar! 🚀**
