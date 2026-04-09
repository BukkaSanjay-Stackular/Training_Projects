"""
Project Configuration Manager for SDLC Agentic System

Manages multiple project configurations, allowing the system to work with
different GitHub repos, Azure projects, and Docker registries.

Example:
    registry = ProjectRegistry()
    registry.set_active_project("SDLC-Agentic-Workflow")
    project = registry.get_active_project()
    print(f"Working with project: {project.name}")
"""

import os
import json
from dataclasses import dataclass, asdict
from typing import Optional, Dict, List
from pathlib import Path


@dataclass
class ProjectConfig:
    """Configuration for a single SDLC project."""
    
    name: str
    github_owner: str
    github_repo: str
    azure_org: str
    azure_project: str
    docker_namespace: str
    description: str = ""
    
    def __str__(self) -> str:
        return f"{self.name} ({self.description})" if self.description else self.name
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> "ProjectConfig":
        """Create from dictionary."""
        return cls(**data)


class ProjectRegistry:
    """Registry for managing multiple project configurations."""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize ProjectRegistry.
        
        Args:
            config_file: Path to projects.json. If not provided, uses default in agents/.
        """
        self.projects: Dict[str, ProjectConfig] = {}
        self.active_project: Optional[str] = None
        
        # Determine config file path
        if config_file is None:
            config_file = os.path.join(os.path.dirname(__file__), "projects.json")
        
        self.config_file = config_file
        
        # Load projects
        self.load_projects()
        
        print(f"[ProjectRegistry] Initialized with {len(self.projects)} project(s)")
        if self.active_project:
            print(f"[ProjectRegistry] Active project: {self.active_project}")
    
    def load_projects(self) -> bool:
        """
        Load projects from projects.json file.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not os.path.exists(self.config_file):
                print(f"[ProjectRegistry] Config file not found: {self.config_file}")
                return False
            
            with open(self.config_file, 'r') as f:
                data = json.load(f)
            
            # Load projects
            projects_data = data.get("projects", [])
            for project_data in projects_data:
                project = ProjectConfig.from_dict(project_data)
                self.projects[project.name] = project
                print(f"  ✓ Loaded project: {project.name}")
            
            # Load active project
            self.active_project = data.get("active_project")
            
            return True
        
        except Exception as e:
            print(f"[ProjectRegistry] Error loading projects: {str(e)}")
            return False
    
    def save_projects(self) -> bool:
        """
        Save projects to projects.json file.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            data = {
                "projects": [p.to_dict() for p in self.projects.values()],
                "active_project": self.active_project,
            }
            
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"[ProjectRegistry] Saved {len(self.projects)} project(s) to {self.config_file}")
            return True
        
        except Exception as e:
            print(f"[ProjectRegistry] Error saving projects: {str(e)}")
            return False
    
    def add_project(self, project: ProjectConfig) -> bool:
        """
        Add a new project to the registry.
        
        Args:
            project: ProjectConfig instance
        
        Returns:
            True if successful
        """
        if project.name in self.projects:
            print(f"[ProjectRegistry] Project '{project.name}' already exists")
            return False
        
        self.projects[project.name] = project
        print(f"[ProjectRegistry] Added project: {project.name}")
        
        # Auto-set as active if it's the first project
        if self.active_project is None:
            self.active_project = project.name
            print(f"[ProjectRegistry] Set as active project")
        
        return True
    
    def get_project(self, name: str) -> Optional[ProjectConfig]:
        """
        Get a project by name.
        
        Args:
            name: Project name
        
        Returns:
            ProjectConfig or None if not found
        """
        return self.projects.get(name)
    
    def list_projects(self) -> List[str]:
        """
        List all project names.
        
        Returns:
            List of project names
        """
        return list(self.projects.keys())
    
    def set_active_project(self, name: str) -> bool:
        """
        Set the active project.
        
        Args:
            name: Project name
        
        Returns:
            True if successful, False if project not found
        """
        if name not in self.projects:
            print(f"[ProjectRegistry] Project '{name}' not found")
            return False
        
        self.active_project = name
        print(f"[ProjectRegistry] Active project set to: {name}")
        return True
    
    def get_active_project(self) -> Optional[ProjectConfig]:
        """
        Get the currently active project.
        
        Returns:
            Active ProjectConfig or None
        """
        if self.active_project is None:
            return None
        
        return self.projects.get(self.active_project)
    
    def get_active_project_name(self) -> Optional[str]:
        """
        Get the name of the currently active project.
        
        Returns:
            Active project name or None
        """
        return self.active_project
    
    def print_projects(self) -> None:
        """Print all projects in a formatted way."""
        print("\n" + "="*70)
        print("AVAILABLE PROJECTS")
        print("="*70)
        
        if not self.projects:
            print("No projects configured")
            return
        
        for name, project in self.projects.items():
            is_active = "✓ ACTIVE" if name == self.active_project else ""
            print(f"\n📦 {name} {is_active}")
            print(f"   Description: {project.description}")
            print(f"   GitHub:      {project.github_owner}/{project.github_repo}")
            print(f"   Azure:       {project.azure_org}/{project.azure_project}")
            print(f"   Docker:      {project.docker_namespace}")
        
        print("\n" + "="*70 + "\n")


def main():
    """Test the ProjectRegistry."""
    print("[TEST] ProjectRegistry\n")
    
    # Initialize registry
    registry = ProjectRegistry()
    
    # Print all projects
    registry.print_projects()
    
    # Get active project
    active = registry.get_active_project()
    if active:
        print(f"✓ Active project retrieved: {active.name}")
        print(f"  GitHub: {active.github_owner}/{active.github_repo}")
        print(f"  Azure: {active.azure_org}/{active.azure_project}")
    else:
        print("❌ No active project")
    
    # List projects
    projects = registry.list_projects()
    print(f"\n✓ Total projects: {len(projects)}")
    print(f"  Projects: {', '.join(projects)}")


if __name__ == "__main__":
    main()
