/* Read repository text using TypeScript's AST. Never load or execute repository modules. */
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto');
const ROOT=__dirname, SNAP=path.join(ROOT,'snapshot'), BASE=path.join(SNAP,'apps/backend');
const ts=require('./vendor/typescript/lib/typescript.js');
const SHA='2c853ab7da91d0dcfc70505e529eeb25a47ac0be';
const OUT=path.join(ROOT,'data');fs.mkdirSync(OUT,{recursive:true});
const manifest=JSON.parse(fs.readFileSync(path.join(ROOT,'snapshot_manifest.json'),'utf8'));
const sourcePaths=manifest.map(x=>x.path).filter(x=>x.endsWith('.ts')).sort();
const sourceSet=new Set(sourcePaths), configPath=path.join(BASE,'tsconfig.json');
const cfg=ts.readConfigFile(configPath,ts.sys.readFile);if(cfg.error)throw Error(ts.flattenDiagnosticMessageText(cfg.error.messageText,'\n'));
const converted=ts.convertCompilerOptionsFromJson(cfg.config.compilerOptions,BASE);
if(converted.errors.length)throw Error('Compiler configuration conversion failed');
const options=converted.options, pkg=JSON.parse(fs.readFileSync(path.join(BASE,'package.json'),'utf8'));
const declared=new Set([...Object.keys(pkg.dependencies||{}),...Object.keys(pkg.devDependencies||{})]);
const rootPackage=s=>s.startsWith('@')?s.split('/').slice(0,2).join('/'):s.split('/')[0];
const aliasKeys=Object.keys(options.paths||{});
const isAlias=s=>aliasKeys.some(k=>k.includes('*')?s.startsWith(k.split('*')[0])&&s.endsWith(k.split('*')[1]):s===k);
function rel(p){return path.relative(SNAP,p).split(path.sep).join('/');}
function permitted(p){const q=path.resolve(p);return q.startsWith(BASE+path.sep)||q===BASE;}
// A restricted host prevents resolution against unrelated local projects/node_modules.
const host={fileExists:p=>permitted(p)&&fs.existsSync(p)&&fs.statSync(p).isFile(),readFile:p=>permitted(p)&&fs.existsSync(p)?fs.readFileSync(p,'utf8'):undefined,directoryExists:p=>permitted(p)&&fs.existsSync(p)&&fs.statSync(p).isDirectory(),getCurrentDirectory:()=>BASE,realpath:p=>p};
const cache=ts.createModuleResolutionCache(BASE,x=>x,options);
const records=[], files=[], diagnostics=[];
function resolve(spec,source){
 if(spec===null)return {status:'computed_specifier',target:null,reason:'Cannot resolve a non-literal specifier statically'};
 const rr=ts.resolveModuleName(spec,path.join(SNAP,source),options,host,cache).resolvedModule;
 if(rr){const target=rel(rr.resolvedFileName);if(sourceSet.has(target))return {status:'internal_resolved',target,reason:'TypeScript module resolution using pinned backend tsconfig'};
 return {status:'resolved_non_source',target,reason:'Target is not an analyzed TypeScript source file'};}
 if(spec.startsWith('.')||isAlias(spec))return {status:'internal_unresolved',target:null,reason:'Relative or configured alias target absent/unresolved in pinned snapshot'};
 if(declared.has(rootPackage(spec)))return {status:'external_package',target:null,reason:'Declared package dependency, excluded from repository-file graph'};
 if(spec.startsWith('node:')||ts.getSupportedExtensions&&['assert','buffer','child_process','crypto','events','fs','http','https','net','os','path','stream','timers','tls','url','util','zlib'].includes(spec.split('/')[0]))return {status:'external_builtin',target:null,reason:'Node builtin, excluded from repository-file graph'};
 return {status:'unresolved_bare',target:null,reason:'Bare specifier not resolved or declared; coverage remains incomplete'};
}
for(const file of sourcePaths){
 const text=fs.readFileSync(path.join(SNAP,file),'utf8');
 const sf=ts.createSourceFile(file,text,ts.ScriptTarget.Latest,true,ts.ScriptKind.TS);
 const parseErrors=sf.parseDiagnostics.map(d=>({file,line:sf.getLineAndCharacterOfPosition(d.start||0).line+1,message:ts.flattenDiagnosticMessageText(d.messageText,'\n')}));diagnostics.push(...parseErrors);
 const before=records.length;
 function emit(node,kind,specNode,typeOnly=false){
  const spec=specNode&&ts.isStringLiteralLike(specNode)?specNode.text:null;
  const pos=sf.getLineAndCharacterOfPosition(node.getStart(sf));const resolution=resolve(spec,file);
  records.push({reference_id:'R'+String(records.length+1).padStart(6,'0'),source_file:file,target_file:resolution.target,module_specifier:spec,syntax_kind:kind,type_only:typeOnly,line:pos.line+1,column:pos.character+1,resolution_status:resolution.status,resolution_reason:resolution.reason,source_text:node.getText(sf),source_url:`https://github.com/skkuding/codedang/blob/${SHA}/${file}#L${pos.line+1}`,target_is_barrel:resolution.target?path.basename(resolution.target)==='index.ts':false});
 }
 function visit(node){
  if(ts.isImportDeclaration(node)){
   const c=node.importClause;let only=!!c?.isTypeOnly;
   if(c&&!only&&!c.name&&c.namedBindings&&ts.isNamedImports(c.namedBindings)&&c.namedBindings.elements.length)only=c.namedBindings.elements.every(e=>e.isTypeOnly);
   emit(node,'import_declaration',node.moduleSpecifier,only);
  }else if(ts.isExportDeclaration(node)&&node.moduleSpecifier){
   let only=!!node.isTypeOnly;
   if(!only&&node.exportClause&&ts.isNamedExports(node.exportClause)&&node.exportClause.elements.length)only=node.exportClause.elements.every(e=>e.isTypeOnly);
   emit(node,'reexport_declaration',node.moduleSpecifier,only);
  }else if(ts.isImportEqualsDeclaration(node)&&ts.isExternalModuleReference(node.moduleReference))emit(node,'import_equals',node.moduleReference.expression,!!node.isTypeOnly);
  else if(ts.isImportTypeNode(node)&&ts.isLiteralTypeNode(node.argument))emit(node,'import_type',node.argument.literal,true);
  else if(ts.isCallExpression(node)&&node.expression.kind===ts.SyntaxKind.ImportKeyword)emit(node,'dynamic_import',node.arguments[0],false);
  else if(ts.isCallExpression(node)&&ts.isIdentifier(node.expression)&&node.expression.text==='require')emit(node,'require_call',node.arguments[0],false);
  ts.forEachChild(node,visit);
 }
 visit(sf);
 const own=records.slice(before), uncertain=own.filter(x=>['internal_unresolved','unresolved_bare','computed_specifier','resolved_non_source'].includes(x.resolution_status));
 const ownConfig=manifest.filter(x=>x.path.startsWith('apps/backend/')&&/tsconfig.*\.json$/.test(x.path));
 files.push({file_path:file,submodule:file.split('/').slice(2,4).join('/'),source_sha256:crypto.createHash('sha256').update(text).digest('hex'),parse_error_count:parseErrors.length,reference_count:own.length,resolved_reference_count:own.filter(x=>x.resolution_status==='internal_resolved').length,uncertain_reference_count:uncertain.length,internal_resolution_complete:!parseErrors.length&&!uncertain.length});
}
const grouped=new Map();
for(const r of records.filter(x=>x.resolution_status==='internal_resolved')){
 const key=JSON.stringify([r.source_file,r.target_file]);if(!grouped.has(key))grouped.set(key,[]);grouped.get(key).push(r);
}
const edges=[...grouped.entries()].map(([k,rs],i)=>{const [a,b]=JSON.parse(k);return {edge_id:'E'+String(i+1).padStart(5,'0'),source_file:a,target_file:b,reference_count:rs.length,syntax_kinds:[...new Set(rs.map(x=>x.syntax_kind))],all_type_only:rs.every(x=>x.type_only),has_import_declaration:rs.some(x=>x.syntax_kind==='import_declaration'),has_reexport:rs.some(x=>x.syntax_kind==='reexport_declaration'),has_dynamic_import:rs.some(x=>x.syntax_kind==='dynamic_import'),reference_ids:rs.map(x=>x.reference_id),target_is_barrel:rs.some(x=>x.target_is_barrel)};});
const statuses={};for(const r of records)statuses[r.resolution_status]=(statuses[r.resolution_status]||0)+1;
const configInventory=manifest.filter(x=>/tsconfig.*\.json$/.test(x.path)).map(x=>{const v=ts.readConfigFile(path.join(SNAP,x.path),ts.sys.readFile);return {file:x.path,extends:v.config?.extends||null,overrides_paths:!!v.config?.compilerOptions?.paths,overrides_base_url:!!v.config?.compilerOptions?.baseUrl};});
if(configInventory.some(x=>x.file!=='apps/backend/tsconfig.json'&&(x.overrides_paths||x.overrides_base_url)))throw Error('Nested resolution overrides require separate analysis');
const meta={repository:'https://github.com/skkuding/codedang',snapshot_sha:SHA,scope:'apps/backend/**/*.ts at pinned HEAD only',typescript_version:ts.version,source_files:files.length,source_files_parsed_without_error:files.filter(x=>!x.parse_error_count).length,files_with_complete_internal_resolution:files.filter(x=>x.internal_resolution_complete).length,syntactic_references:records.length,unique_directed_internal_reference_edges:edges.length,status_counts:statuses,config_inventory:configInventory,compiler_options:{module:ts.ModuleKind[options.module],moduleResolution:options.moduleResolution?ts.ModuleResolutionKind[options.moduleResolution]:'Node10 (CommonJS default)',baseUrl:'apps/backend',paths:options.paths},limitations:['Direct syntactic module references, not a call graph or runtime dependency proof.','Reexports point to the literal module file. Barrel targets remain index.ts; transitive paths are separate from direct edges.','Type-only and runtime-form syntax are tagged. Runtime-form does not prove emitted runtime use.','External dependencies are identified but not downloaded or resolved into package internals.','Unresolved aliases, generated targets and computed imports remain explicit unknowns.','Current static snapshot joined to historical co-change. This does not reconstruct past dependency graphs.','Other languages and frontend are outside this extraction scope.','Repository source, build scripts and config scripts are never executed.']};
for(const [name,value] of Object.entries({files,references:records,edges,diagnostics,metadata:meta}))fs.writeFileSync(path.join(OUT,name+'.json'),JSON.stringify(value,null,2));
console.log(JSON.stringify(meta,null,2));
