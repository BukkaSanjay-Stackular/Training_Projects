import fs from 'node:fs';
import path from 'node:path';

export class FileSystemService {
  ensureDir(dirPath: string): void {
    fs.mkdirSync(dirPath, { recursive: true });
  }

  writeFile(filePath: string, content: string): void {
    this.ensureDir(path.dirname(filePath));
    fs.writeFileSync(filePath, content, 'utf8');
  }

  readFile(filePath: string): string {
    return fs.readFileSync(filePath, 'utf8');
  }

  listFilesRecursively(rootPath: string): string[] {
    if (!fs.existsSync(rootPath)) {
      return [];
    }

    const walk = (dirPath: string): string[] => {
      const entries = fs.readdirSync(dirPath, { withFileTypes: true });
      return entries.flatMap((entry) => {
        const resolved = path.join(dirPath, entry.name);
        if (entry.isDirectory()) {
          return walk(resolved);
        }
        return [resolved];
      });
    };

    return walk(rootPath);
  }
}
