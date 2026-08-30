#!/usr/bin/env python3
# ============================================
#   TBF-ORG v1.0 — Cyberpunk Organizer
#   by TBFPUMBA — Technology. Security. Efficiency.
# ============================================

import os
import sys
import time
import shutil
import random
import string
import hashlib
import platform
from datetime import datetime
from pathlib import Path

# ============================================
#   КРАСИВІ БІБЛІОТЕКИ
# ============================================
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.prompt import Prompt
    from rich import box
    from rich.align import Align
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    from rich.text import Text
    from rich.columns import Columns
    from rich.layout import Layout
    from rich.live import Live
    from rich.rule import Rule
    from rich.syntax import Syntax
    from rich.markdown import Markdown
    from rich.tree import Tree
    from rich.console import Group
    from rich.emoji import Emoji
except ImportError:
    print("[!] Установите rich: pip install rich")
    sys.exit(1)

try:
    import colorama
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
except ImportError:
    pass

try:
    import pyfiglet
except ImportError:
    pyfiglet = None

console = Console()

# ============================================
#   КОЛЬОРИ (ANSI + RICH)
# ============================================
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
PURPLE = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
RESET = "\033[0m"
BOLD = "\033[1m"

# ============================================
#   БАНЕР (PYFIGLET + ASCII)
# ============================================
def generate_banner():
    if pyfiglet:
        try:
            fig = pyfiglet.Figlet(font="cyberlarge", width=100)
            return fig.renderText("TBF-ORG")
        except:
            pass
    
    return """
[bold purple]╔══════════════════════════════════════════════════════════════════╗
[bold purple]║                                                                  ║
[bold purple]║    ████████╗██████╗ ███████╗    ██████╗  ██████╗ ██████╗      ║
[bold purple]║    ╚══██╔══╝██╔══██╗██╔════╝    ██╔══██╗██╔══██╗██╔══██╗     ║
[bold purple]║       ██║   ██████╔╝█████╗      ██████╔╝██████╔╝██████╔╝     ║
[bold purple]║       ██║   ██╔══██╗██╔══╝      ██╔══██╗██╔══██╗██╔══██╗     ║
[bold purple]║       ██║   ██████╔╝██║         ██║  ██║██║  ██║██║  ██║     ║
[bold purple]║       ╚═╝   ╚═════╝ ╚═╝         ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝     ║
[bold purple]║                                                                  ║
[bold purple]║               TBF-ORG v1.0 — CYBERPUNK EDITION                 ║
[bold purple]║          by TBFPUMBA — Technology. Security. Efficiency.        ║
[bold purple]║                                                                  ║
[bold purple]╚══════════════════════════════════════════════════════════════════╝[/bold purple]"""

# ============================================
#   ФУНКЦІЇ ОРГАНІЗАЦІЇ
# ============================================

def get_file_type(filename):
    """Определяет тип файла по расширению"""
    ext = filename.suffix.lower() if hasattr(filename, 'suffix') else ''
    if isinstance(filename, str):
        ext = os.path.splitext(filename)[1].lower()
    
    types = {
        'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp', '.ico', '.tiff'],
        'documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx', '.csv', '.md'],
        'archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz', '.iso'],
        'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a'],
        'video': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'],
        'code': ['.py', '.js', '.html', '.css', '.php', '.java', '.c', '.cpp', '.h', '.go', '.rs', '.ts', '.jsx', '.tsx'],
        'executables': ['.exe', '.msi', '.app', '.deb', '.rpm', '.apk'],
        'fonts': ['.ttf', '.otf', '.woff', '.woff2', '.eot'],
        'databases': ['.db', '.sqlite', '.sql', '.json', '.xml', '.yaml', '.yml']
    }
    
    for category, extensions in types.items():
        if ext in extensions:
            return category
    return 'others'

def get_size_category(size):
    """Определяет категорию размера файла"""
    if size < 1024 * 10:  # < 10 KB
        return 'tiny'
    elif size < 1024 * 1024:  # < 1 MB
        return 'small'
    elif size < 1024 * 10:  # < 10 MB
        return 'medium'
    elif size < 1024 * 100:  # < 100 MB
        return 'large'
    else:
        return 'huge'

def format_size(size):
    """Форматирует размер файла в читаемый вид"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"

def organize_by_type(path):
    """Организует файлы по типам"""
    if not os.path.exists(path):
        console.print(f"[red]❌ Папка '{path}' не существует![/red]")
        return
    
    files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
    
    if not files:
        console.print("[yellow]⚠️ В папке нет файлов![/yellow]")
        return
    
    moved = 0
    with Progress(
        SpinnerColumn(spinner_name="dots12"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=50),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Организация файлов...", total=len(files))
        
        for filename in files:
            file_path = os.path.join(path, filename)
            if os.path.isfile(file_path):
                file_type = get_file_type(filename)
                dest_dir = os.path.join(path, file_type)
                
                if not os.path.exists(dest_dir):
                    os.makedirs(dest_dir)
                
                dest_path = os.path.join(dest_dir, filename)
                if not os.path.exists(dest_path):
                    shutil.move(file_path, dest_path)
                    moved += 1
            
            progress.update(task, advance=1)
    
    console.print(f"[green]✅ Перемещено {moved} файлов в папки по типам![/green]")

def organize_by_date(path):
    """Организует файлы по дате создания"""
    if not os.path.exists(path):
        console.print(f"[red]❌ Папка '{path}' не существует![/red]")
        return
    
    files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
    
    if not files:
        console.print("[yellow]⚠️ В папке нет файлов![/yellow]")
        return
    
    moved = 0
    with Progress(
        SpinnerColumn(spinner_name="dots12"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=50),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Организация по датам...", total=len(files))
        
        for filename in files:
            file_path = os.path.join(path, filename)
            if os.path.isfile(file_path):
                try:
                    mtime = os.path.getmtime(file_path)
                    date = datetime.fromtimestamp(mtime).strftime("%Y-%m")
                    dest_dir = os.path.join(path, date)
                    
                    if not os.path.exists(dest_dir):
                        os.makedirs(dest_dir)
                    
                    dest_path = os.path.join(dest_dir, filename)
                    if not os.path.exists(dest_path):
                        shutil.move(file_path, dest_path)
                        moved += 1
                except:
                    pass
            
            progress.update(task, advance=1)
    
    console.print(f"[green]✅ Перемещено {moved} файлов в папки по датам![/green]")

def organize_by_size(path):
    """Организует файлы по размеру"""
    if not os.path.exists(path):
        console.print(f"[red]❌ Папка '{path}' не существует![/red]")
        return
    
    files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
    
    if not files:
        console.print("[yellow]⚠️ В папке нет файлов![/yellow]")
        return
    
    size_categories = {
        'tiny': 'tiny_ (< 10 KB)',
        'small': 'small_ (10 KB - 1 MB)',
        'medium': 'medium_ (1 MB - 10 MB)',
        'large': 'large_ (10 MB - 100 MB)',
        'huge': 'huge_ (> 100 MB)'
    }
    
    moved = 0
    with Progress(
        SpinnerColumn(spinner_name="dots12"),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=50),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Организация по размерам...", total=len(files))
        
        for filename in files:
            file_path = os.path.join(path, filename)
            if os.path.isfile(file_path):
                try:
                    size = os.path.getsize(file_path)
                    category = get_size_category(size)
                    dest_dir = os.path.join(path, size_categories[category])
                    
                    if not os.path.exists(dest_dir):
                        os.makedirs(dest_dir)
                    
                    dest_path = os.path.join(dest_dir, filename)
                    if not os.path.exists(dest_path):
                        shutil.move(file_path, dest_path)
                        moved += 1
                except:
                    pass
            
            progress.update(task, advance=1)
    
    console.print(f"[green]✅ Перемещено {moved} файлов в папки по размерам![/green]")

def clean_empty_dirs(path):
    """Удаляет пустые папки"""
    if not os.path.exists(path):
        console.print(f"[red]❌ Папка '{path}' не существует![/red]")
        return
    
    deleted = 0
    for root, dirs, files in os.walk(path, topdown=False):
        for dir_name in dirs:
            dir_path = os.path.join(root, dir_name)
            try:
                if not os.listdir(dir_path):
                    os.rmdir(dir_path)
                    deleted += 1
            except:
                pass
    
    console.print(f"[green]✅ Удалено {deleted} пустых папок![/green]")

def show_stats(path):
    """Показывает статистику по папке"""
    if not os.path.exists(path):
        console.print(f"[red]❌ Папка '{path}' не существует![/red]")
        return
    
    total_files = 0
    total_size = 0
    type_stats = {}
    
    for root, dirs, files in os.walk(path):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                size = os.path.getsize(file_path)
                total_files += 1
                total_size += size
                
                file_type = get_file_type(file)
                if file_type not in type_stats:
                    type_stats[file_type] = {'count': 0, 'size': 0}
                type_stats[file_type]['count'] += 1
                type_stats[file_type]['size'] += size
            except:
                pass
    
    console.print(Panel(
        f"[cyan]📁 Всего файлов:[/cyan] [bold]{total_files}[/bold]\n"
        f"[cyan]💾 Общий размер:[/cyan] [bold]{format_size(total_size)}[/bold]\n"
        f"[cyan]📂 Типов:[/cyan] [bold]{len(type_stats)}[/bold]",
        title="📊 Статистика",
        border_style="blue"
    ))
    
    if type_stats:
        table = Table(title="📈 Статистика по типам", box=box.ROUNDED)
        table.add_column("Тип", style="cyan")
        table.add_column("Количество", style="yellow")
        table.add_column("Размер", style="green")
        
        for file_type, stats in sorted(type_stats.items(), key=lambda x: x[1]['size'], reverse=True):
            table.add_row(
                file_type.capitalize(),
                str(stats['count']),
                format_size(stats['size'])
            )
        
        console.print(table)
    
    input("\n[dim]Нажмите Enter...[/dim]")

# ============================================
#   МЕНЮ
# ============================================

def show_menu():
    os.system('clear')
    console.print(Align.center(generate_banner()))
    console.print()
    
    console.print("[bold red]┌─────────────────────────────────────────────────────────────┐[/bold red]")
    console.print("[bold red]│[/bold red] [bold yellow]📂 TBF-ORG — ГЛАВНОЕ МЕНЮ[/bold yellow]                            [bold red]│[/bold red]")
    console.print("[bold red]├─────────────────────────────────────────────────────────────┤[/bold red]")
    console.print("[bold red]│[/bold red] [bold cyan]1.[/bold cyan] 📁 Организовать по типам                      [bold red]│[/bold red]")
    console.print("[bold red]│[/bold red] [bold cyan]2.[/bold cyan] 📅 Организовать по датам                      [bold red]│[/bold red]")
    console.print("[bold red]│[/bold red] [bold cyan]3.[/bold cyan] 📊 Организовать по размерам                   [bold red]│[/bold red]")
    console.print("[bold red]│[/bold red] [bold cyan]4.[/bold cyan] 🗑️ Удалить пустые папки                      [bold red]│[/bold red]")
    console.print("[bold red]│[/bold red] [bold cyan]5.[/bold cyan] 📊 Показать статистику                      [bold red]│[/bold red]")
    console.print("[bold red]│[/bold red] [bold cyan]6.[/bold cyan] 🎨 Показать структуру папок                 [bold red]│[/bold red]")
    console.print("[bold red]│[/bold red] [bold cyan]7.[/bold cyan] 🔄 Сбросить организацию                     [bold red]│[/bold red]")
    console.print("[bold red]├─────────────────────────────────────────────────────────────┤[/bold red]")
    console.print("[bold red]│[/bold red] [bold red]0.[/bold red] ❌ ВЫХОД                                       [bold red]│[/bold red]")
    console.print("[bold red]└─────────────────────────────────────────────────────────────┘[/bold red]")
    console.print()
    
    return Prompt.ask("[bold green]TBF-ORG>[/bold green]")

def show_folder_structure(path, prefix=""):
    """Показывает структуру папок в виде дерева"""
    if not os.path.exists(path):
        console.print(f"[red]❌ Папка '{path}' не существует![/red]")
        return
    
    console.print(f"[bold cyan]📂 Структура папки: {path}[/bold cyan]")
    console.print()
    
    tree = Tree(f"[bold green]📁 {os.path.basename(path)}[/bold green]")
    
    def add_to_tree(tree, current_path):
        try:
            items = sorted(os.listdir(current_path))
            for item in items:
                item_path = os.path.join(current_path, item)
                if os.path.isdir(item_path):
                    branch = tree.add(f"[bold blue]📁 {item}[/bold blue]")
                    add_to_tree(branch, item_path)
                else:
                    size = os.path.getsize(item_path)
                    tree.add(f"[white]📄 {item}[/white] [dim]({format_size(size)})[/dim]")
        except:
            pass
    
    add_to_tree(tree, path)
    console.print(tree)
    input("\n[dim]Нажмите Enter...[/dim]")

def reset_organization(path):
    """Сбрасывает организацию (перемещает все файлы обратно)"""
    if not os.path.exists(path):
        console.print(f"[red]❌ Папка '{path}' не существует![/red]")
        return
    
    types = ['images', 'documents', 'archives', 'audio', 'video', 'code', 'executables', 'fonts', 'databases', 'others']
    size_categories = ['tiny_ (< 10 KB)', 'small_ (10 KB - 1 MB)', 'medium_ (1 MB - 10 MB)', 'large_ (10 MB - 100 MB)', 'huge_ (> 100 MB)']
    
    moved = 0
    for root, dirs, files in os.walk(path, topdown=False):
        for dir_name in dirs:
            if dir_name in types or dir_name in size_categories:
                dir_path = os.path.join(root, dir_name)
                for file in os.listdir(dir_path):
                    file_path = os.path.join(dir_path, file)
                    if os.path.isfile(file_path):
                        shutil.move(file_path, path)
                        moved += 1
                try:
                    os.rmdir(dir_path)
                except:
                    pass
    
    console.print(f"[green]✅ Перемещено {moved} файлов обратно в корень![/green]")
    input("\n[dim]Нажмите Enter...[/dim]")

# ============================================
#   MAIN
# ============================================

def main():
    while True:
        choice = show_menu()
        
        if choice in ["1", "2", "3", "4", "5", "6", "7"]:
            path = Prompt.ask("[bold green]📝 Введите путь к папке[/bold green]", default=os.getcwd())
            
            if choice == "1":
                organize_by_type(path)
            elif choice == "2":
                organize_by_date(path)
            elif choice == "3":
                organize_by_size(path)
            elif choice == "4":
                clean_empty_dirs(path)
            elif choice == "5":
                show_stats(path)
            elif choice == "6":
                show_folder_structure(path)
            elif choice == "7":
                reset_organization(path)
            
            if choice not in ["5", "6"]:
                input("\n[dim]Нажмите Enter...[/dim]")
        
        elif choice == "0":
            console.print("\n[green]👋 До свидания![/green]")
            sys.exit(0)
        else:
            console.print("[red]❌ Неверный выбор![/red]")
            time.sleep(1)

if __name__ == "__main__":
    main()
