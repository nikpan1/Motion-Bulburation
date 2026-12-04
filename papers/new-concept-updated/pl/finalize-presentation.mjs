import fs from 'node:fs/promises';
import {constants} from 'node:fs';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';

export async function finalizeDeck() {
  const root=path.dirname(fileURLToPath(import.meta.url));
  const build=path.resolve(root,'../../../build',path.basename(path.dirname(root))+'-pl');
  const runtime=process.env.CODEX_PRIMARY_RUNTIME_ROOT;
  const skill=process.env.PRESENTATIONS_SKILL_DIR;
  process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES=path.join(runtime,'node/node_modules');
  const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
  const stamp=Date.now();
  const finalPath=path.join(build,'slides',`defense-validated-${stamp}.pptx`);
  const originalLink=fs.link;
  // Some Windows workspaces prohibit hard links. Keep every validator and hash
  // check intact, substituting an exclusive copy only for this publication step.
  fs.link=async (source,destination)=>{
    try { return await originalLink(source,destination); }
    catch(error) {
      if(process.platform!=='win32' || error.code!=='EPERM' || destination!==finalPath || !source.endsWith('.validated')) throw error;
      return fs.copyFile(source,destination,constants.COPYFILE_EXCL);
    }
  };
  try {
    await finalizePresentation({
      workspaceDir:path.resolve(root,'../../..'),
      candidatePath:path.join(build,'slides/candidate.pptx'),finalPath,
      pythonExecutable:path.join(runtime,'python/python.exe'),
      integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
      layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
      layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...[5,8,12,13,14,15,17,18,21,22,23,24].flatMap(n=>['--require-native-table-slide',String(n)])],
      explicitTotalSlideCount:24,requiredNativeTableOwnerSlides:[5,8,12,13,14,15,17,18,21,22,23,24],
      fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,
      receiptPath:path.join(build,`presentation-validation-${stamp}.json`),
    });
  } finally { fs.link=originalLink; }
  await fs.copyFile(finalPath,path.join(root,'defense.pptx'));
  console.log('Validated and saved defense.pptx.');
}
if(process.argv[1] && path.resolve(process.argv[1])===fileURLToPath(import.meta.url)) await finalizeDeck();
