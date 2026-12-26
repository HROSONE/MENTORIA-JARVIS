# Biblioteca Universal de Animações Profissionais (`biblioteca3d/animacoes/`)

Pacote unificado de **117+ animações profissionais livres para uso comercial (CC0 / Domínio Público)** com **retarget universal automático** para **todos os personagens 3D do projeto**:
- **Elenco (21 personagens):** `policial`, `bombeiro`, `soldado`, `aviador`, `astronauta`, `jovem_a/b/c`, `homem`, `pai`, `mae`, `davi`, `teo`, `lia`, `nina`, `velha`, `maniaco`, `faxineira`, `entregador`, `terno2/3`...
- **Corredor:** `corredor.glb`, `corredor-colorido.glb`
- **Realistas (MakeHuman/Unreal):** `lucas10`, `lucas12`, `maratonista`, `mendes`, `rocha`, `professora`, `trilheiro` (incluindo movimento automático dos 5 dedos das mãos!)

## Movimento fluido (`fluido.js`): usar em toda cena com gente
`fluir([atores], quadro, dur)` toca a cena sem desenhar a 60 poses por segundo e trata o movimento antes do render: arranques e paradas suaves, cabeça que chega antes do corpo, braços e mãos que atrasam e assentam, pés travados no chão com passos de verdade, peso na perna de apoio e respiração. Exemplo pronto: `cinco_casos/js/base3d.js` e `cinco_casos/js/gente.js`.
- **Pose de base = captura real:** `P.emPe(t)` (espera), `P.atuar(clipe, t, { de, ate })` (gesto de uma captura), `P.andarPor(t, [pontos], t0, t1)` (anda em curva, com o passo no compasso dos metros andados).
- **Mão que toca o cenário:** `P.fl.contato = { r: true }`. **Arma ou vara nas duas mãos:** `P.fl.maosFirmes = true`. **Sentado ou ajoelhado:** `P.fl.pernas = false`. **Objeto na mão:** `P.presos.push({ obj, osso })`.
- **Conferir:** `?mov=0` no endereço mostra o movimento antigo; `P.medida` mede quanto o pé patina (bom: média abaixo de 0,02 m/s).
- Fontes: [trava dos pés](https://theorangeduck.com/page/inverse-kinematics-foot-locking), [molas](https://theorangeduck.com/page/spring-roll-call), [Kovar e Gleicher 2002](https://gleicher.sites.cs.wisc.edu/video/2002_footskate).

## Fontes Baixadas Localmente
1. `UAL1_Standard.glb` & `UAL1_Standard_RM.glb` — **Quaternius Universal Animation Library 1** (42 animações 30 fps, **CC0 1.0**).
2. `UAL2_Standard.glb` & `UAL2_Standard_RM.glb` — **Quaternius Universal Animation Library 2** (42 animações 30 fps, **CC0 1.0**).
3. `../mocap/cmu/*.json` — **capturas ópticas de estúdio CMU** convertidas a 30 fps (+ mais de 2.300 disponíveis via `python3 ../mocap/baixar.py <código>`; se o site da CMU estiver fora do ar, usar o espelho em BVH com `../mocap/bvh2json.py`).

## Como usar em qualquer personagem (1 linha!)

```js
import { Personagem } from '../biblioteca3d/personagens/elenco/elenco.js';
import { criarLucasReal, URL_REAL } from '../lucas_poder/js/lucasreal.js';
import { instalarAnimacoesUniversal } from '../biblioteca3d/animacoes/universal.js';

// 1) Em qualquer personagem do Elenco ou Corredor:
const policial = await Personagem.carregar('../biblioteca3d/personagens/elenco/policial.glb');
await instalarAnimacoesUniversal(policial);
await policial.tocar('MirarPistola'); // ou 'CorrerSprint', 'AgacharAndar', 'Escalar1m', 'AndarFurtivo'...
// As expressões faciais continuam funcionando junto!
policial.rosto({ expressao: 'raiva', forca: 0.8 });

// 2) Em qualquer personagem Realista (lucas10, lucas12, professora, mendes...):
const lucas = await criarLucasReal({ url: URL_REAL('lucas10') });
await instalarAnimacoesUniversal(lucas);
await lucas.tocar('CorrerSprint');

// Em tempo real:
policial.atualizar(dt);
lucas.atualizar(dt);

// Ou em quadro exato `t` (para vídeos determinísticos window.__frame(t)):
await policial.pose('MirarPistola', t);
await lucas.pose('AcrobaciaRolar', t);
```

## Principais Animações Prontas (Apelidos PT-BR ou Nome Original)

- **Locomoção & Parkour:** `ParadoPro` (`Idle_Loop`), `BracosCruzados` (`Idle_FoldArms_Loop`), `AndarPro` (`Walk_Loop`), `AndarFormal` (`Walk_Formal_Loop`), `CarregarAndando` (`Walk_Carry_Loop`), `Trotar` (`Jog_Fwd_Loop`), `CorrerSprint` (`Sprint_Loop`), `AgacharParado` (`Crouch_Idle_Loop`), `AgacharAndar` (`Crouch_Fwd_Loop`), `AndarDeCostas` (`cmu:69_34`), `AndarFurtivo` (`cmu:120_09`), `Mancar` (`cmu:77_19`), `PularInicio` (`Jump_Start`), `PuloNinja` (`NinjaJump_Start`), `AcrobaciaRolar` (`Roll`), `EscorregarLoop` (`Slide_Loop`), `Escalar1m` (`ClimbUp_1m`), `SubirEscada` (`cmu:13_33`), `NadarFrente` (`Swim_Fwd_Loop`), `Empurrar` (`Push_Loop`).
- **Cotidiano & Atuação:** `ConversarEmPe` (`Idle_Talking_Loop`), `ConversarCelular` (`Idle_TalkingPhone_Loop`), `SentarEntrar` (`Sitting_Enter`), `SentadoParado` (`Sitting_Idle_Loop`), `ConversarSentado` (`Sitting_Talking_Loop`), `Dirigir` (`Driving_Loop`), `Interagir` (`Interact`), `PegarNaMesa` (`PickUp_Table`), `PegarNoChao` (`cmu:69_69`), `CarregarMala` (`cmu:70_03`), `ComerBeber` (`Consume`), `ConsertarAjoelhado` (`Fixing_Kneeling`), `LevantarDoChao` (`LayToIdle`), `Dancar` (`Dance_Loop`), `Rir` (`cmu:13_14`), `Chorar` (`cmu:79_72`), `AcenarApontar` (`cmu:13_27`), `Comemorar` (`cmu:142_09`).
- **Ação, Tiro & Combate:** `PistolaParado` (`Pistol_Idle_Loop`), `MirarPistola` (`Pistol_Aim_Neutral`), `AtirarPistola` (`Pistol_Shoot`), `RecarregarPistola` (`Pistol_Reload`), `SocoJab` (`Punch_Jab`), `SocoDireto` (`Punch_Cross`), `SocoGancho` (`Melee_Hook`), `Arremessar` (`OverhandThrow`), `DanoPeito` (`Hit_Chest`), `DanoCabeca` (`Hit_Head`), `DanoEmpurrao` (`Hit_Knockback`), `CairMorto` (`Death01`), `EspadaCombo` (`Sword_Regular_Combo`), `ZumbiAndar` (`Zombie_Walk_Fwd_Loop`).
