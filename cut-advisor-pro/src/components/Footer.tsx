import { Link } from "react-router-dom";
import LogoMark from "./LogoMark";

const Footer = () => {
  return (
    <footer className="border-t border-border mt-16 py-12">
      <div className="max-w-7xl mx-auto px-6 grid grid-cols-1 md:grid-cols-4 gap-12">
        <div className="md:col-span-2">
          <div className="flex items-center gap-3 mb-6">
            <LogoMark className="h-10" />
            <span className="font-mono text-xs text-primary uppercase tracking-[0.2em]">Visage Barber</span>
          </div>
          <p className="text-sm text-foreground max-w-sm font-mono leading-relaxed">
            Agendamento online e visagismo com inteligência artificial para
            barbearias: o cliente marca o horário e descobre o corte que
            combina com o formato do rosto.
          </p>
        </div>
        <div className="space-y-4">
          <div className="font-mono text-[10px] text-muted-foreground uppercase">
            Para clientes
          </div>
          <div className="flex flex-col gap-2 font-mono text-sm uppercase">
            <Link to="/agendar" className="hover:text-primary transition-colors text-foreground">
              Agendar horário
            </Link>
            <Link to="/visagismo" className="hover:text-primary transition-colors text-foreground">
              Visagismo
            </Link>
            <Link to="/catalogo" className="hover:text-primary transition-colors text-foreground">
              Catálogo de cortes
            </Link>
          </div>
        </div>
        <div className="space-y-4">
          <div className="font-mono text-[10px] text-muted-foreground uppercase">
            Barbearia
          </div>
          <div className="flex flex-col gap-2 font-mono text-sm uppercase">
            <Link to="/barbeiro/login" className="hover:text-primary transition-colors text-foreground">
              Área do Barbeiro
            </Link>
            <Link to="/privacidade" className="hover:text-primary transition-colors text-foreground">
              Aviso de privacidade
            </Link>
          </div>
        </div>
      </div>
      <div className="max-w-7xl mx-auto px-6 mt-12 pt-12 border-t border-border/50 flex flex-col md:flex-row justify-between items-center gap-4">
        <span className="font-mono text-[10px] text-muted-foreground">
          © 2026 VISAGE BARBER. TODOS OS DIREITOS RESERVADOS.
        </span>
        <span className="font-mono text-[10px] text-muted-foreground uppercase">
          Projeto de TCC · Versão 1.0.0
        </span>
      </div>
    </footer>
  );
};

export default Footer;
