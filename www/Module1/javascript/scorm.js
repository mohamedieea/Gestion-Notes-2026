
var autoFinishScore = false;
var sendInteractionsScorm = false;

var API = null; /* SCORM API 1.2 & 2004 */
var callAPI = 0;

//Log Console
function logconsole(msg){

	if (typeof console === "undefined" || typeof console.log === "undefined"){
		
	}else{
		console.log(msg)
	}

}

/* Check SCORM API or AlterScorm */
function findAPI(win){

	callAPI = callAPI + 1;

	try{

		if (typeof(win.API_1484_11) != "undefined") {
			if(win.API_1484_11!=null){
				API = win.API_1484_11;
				logconsole("FIND win.API_1484_11");
				return true;
			}
		}
		
		while ((win.API_1484_11 == null) && (win.parent != null) && (win.parent != win) && callAPI<10)
		{
			
			var alterwin = win.parent;
			
			if (typeof(alterwin.API_1484_11) != "undefined") {
				if(alterwin.API_1484_11!=null){
					API = alterwin.API_1484_11;
					logconsole("FIND win.API_1484_11");
					return true;
				}
			}
			
			callAPI = callAPI + 1;

		}
		
		callAPI = 0;
		
		while ((win.API == null) && (win.parent != null) && (win.parent != win) && callAPI<10)
		{
			win = win.parent;
			logconsole("win = win.parent");

			callAPI = callAPI + 1;

		}
		
		API = win.API;
		
	}catch(exception){
		
		logconsole("findAPI error");
		return false;
		
	}

}

/* initialize the SCORM API */
function initAPI(win){
	
	logconsole("initAPI start");
	
	try{

		/* look for the SCORM API up in the frameset */
		findAPI(win);
		
		/* if we still have not found the API, look at the opener and its frameset */
		if ((API == null) && (win.opener != null))
		{
			findAPI(win.opener);
		}

		logconsole("initAPI end");

	}catch(exception){

		logconsole("findAPI error");
		return false;

	}

}

var ScormSubmitted = false; //use this to check whether LMSFinish has been called later.

function ScormStartCom(){
	
	initAPI(window);
	
	if (API != null){
		
		//SCORM 1.2
		if (typeof(API.LMSInitialize) != "undefined") {
			API.LMSInitialize(''); 
			API.LMSSetValue('cmi.core.lesson_status', 'incomplete');
			API.LMSSetValue('cmi.core.score.min', 0);
			API.LMSSetValue('cmi.core.score.max', 100);
			API.LMSCommit('');
			logconsole("Initialize ScormStartCom SCORM 1.2");
		}
		
		//SCORM 2004
		if (typeof(API.Initialize) != "undefined"){
			var r = API.Initialize('');
			if(r==true||r=='true'){
				API.SetValue('cmi.core.lesson_status', 'incomplete');
				API.SetValue('cmi.core.score.min', 0);
				API.SetValue('cmi.core.score.max', 100);
				API.Commit('');
				API.SetValue('cmi.lesson_status', 'incomplete');
				API.SetValue('cmi.score.min', 0);
				API.SetValue('cmi.score.max', 100);				
				API.Commit('');
				logconsole("Initialize ScormStartCom SCORM 2004");
			}else{
				logconsole("Initialize Error");
			}
			
		}
	}
	
}

function ScormInteractionCom(n,id,type,latency,result,answers,description,correctAnswer){
	
	if(sendInteractionsScorm){

		//n : Ludiscape transmet le numéro de l'intéraction
		//id : Ludiscape transmet une série de données pour cette chaîne afin d'identifier la question
		//type : Type de question : qcm tcm drop etc
		//latency : Temps de réponse
		//result : Indique si l'utilisateur a répondu correctement à la question ou non.
		//answers : reponse de l'apprenant
		if (API != null){
			
			if (API){

				if(type=='qcm'||type=='qcmunique'||type=='choice'){
					type='choice';
				}else{
					type='performance';
				}
				
				type='choice';
				
				var FormatAnswersScorm = answers;
				if (FormatAnswersScorm.length > 250){
					FormatAnswersScorm = FormatAnswersScorm.substr(0, 250);
				}
				
				var FormatcorrectAnswer = correctAnswer;
				FormatcorrectAnswer = escapeSco(FormatcorrectAnswer);
				if (FormatcorrectAnswer.length > 150){
					FormatcorrectAnswer = FormatcorrectAnswer.substr(0, 150);
				}

				if (typeof(API.LMSSetValue) != "undefined") {

					try{
						API.LMSSetValue('cmi.objectives.' + n + '.id', id);
					}catch(exception){
					}
					
					//Hack talent
					try{
						if (typeof(API.UpdateInteraction) != "undefined") {
							API.UpdateInteraction('interaction.id',n,id);
						}
					}catch(exception){}
					
					try{
						API.LMSSetValue('cmi.interactions.' + n + ".objectives.0.id", id ); 
					}catch(exception){}
					
					try{
						
						API.LMSSetValue('cmi.objectives.' + n + '.status', API.LMSGetValue('cmi.core.lesson_status'));
						API.LMSSetValue('cmi.objectives.' + n + '.score.min', '0');
						API.LMSSetValue('cmi.objectives.' + n + '.score.max', '100');
						
						
						if(result){
							API.LMSSetValue('cmi.objectives.' + n + '.score.raw', '100');
						}else{
							API.LMSSetValue('cmi.objectives.' + n + '.score.raw', '0');
						}
						
					}catch(exception){}
					
					try{
						
						API.LMSSetValue('cmi.interactions.' + n + '.id', id)
						API.LMSSetValue('cmi.interactions.' + n + '.type', type);
						API.LMSSetValue('cmi.interactions.' + n + '.latency', latency);
					}catch(exception){}

					if(result=="false"){
						result = false;
					}
					
					try{
						if(result){
							API.LMSSetValue('cmi.interactions.' + n + '.result', 'correct');
						}else{
							API.LMSSetValue('cmi.interactions.' + n + '.result', 'incorrect');
						}
					}catch(exception){}
					
					
					try{
						API.LMSSetValue('cmi.interactions.' + n + '.result', result);
					}catch(exception){}
					
					try{
					API.LMSSetValue('cmi.interactions.' + n + '.student_response', FormatAnswersScorm);}catch(exception){}
					try{
					API.LMSSetValue('cmi.interactions.' + n + '.student_response_text', FormatAnswersScorm);}catch(exception){}
					try{
					API.LMSSetValue('cmi.interactions.' + n + '.description', description);}catch(exception){}
					
					if (FormatcorrectAnswer != undefined && FormatcorrectAnswer != null && FormatcorrectAnswer != ""){
						try{
							API.LMSSetValue("cmi.interactions." + n + ".correct_responses.0.pattern", FormatcorrectAnswer);
						}catch(exception){}
						try{
							API.LMSSetValue("cmi.interactions." + n + ".correct_response_text", FormatcorrectAnswer);
						}catch(exception){}
					}
					
					
					try{
						API.LMSSetValue('cmi.session_time', MillisecondsToTime((new Date()).getTime() - ScormStartTime));
					}catch(exception){}
					
					try{
					API.LMSCommit('');}catch(exception){}
					
				}
				
				if (typeof(API.Initialize) != "undefined") {
					
					//Hack talent
					try{
						if (typeof(API.UpdateInteraction) != "undefined") {
							API.UpdateInteraction('interaction.id',n,id);
						}
					}catch(exception){}
					
					try{
					API.SetValue('cmi.objectives.' + n + '.id', id);}catch(exception){}
					try{
					API.SetValue('cmi.objectives.' + n + '.status', API.LMSGetValue('cmi.core.lesson_status'));}catch(exception){}
					try{
					API.SetValue('cmi.objectives.' + n + '.score.min', '0');}catch(exception){}
					try{
					API.SetValue('cmi.objectives.' + n + '.score.max', '100');}catch(exception){}
					try{
					API.SetValue('cmi.objectives.' + n + '.score.raw', '100');}catch(exception){}
					
					try{
					API.SetValue('cmi.interactions.' + n + '.id', id);
					}catch(exception){}
					
					try{
						API.SetValue('cmi.interactions.' + n + '.type', type);
					}catch(exception){}
					
					try{
					API.SetValue('cmi.interactions.' + n + '.latency', MillisecondsToTime2004(latency));
					}catch(exception){}
					
					try{
					API.SetValue('cmi.interactions.' + n + '.latency', latency);
					}catch(exception){}
					
					try{
						if(result=='true'){
							API.SetValue('cmi.interactions.' + n + '.result', 'correct');
						}else{
							API.SetValue('cmi.interactions.' + n + '.result', 'incorrect');
						}
					}catch(exception){}
					
					try{
					API.SetValue('cmi.interactions.' + n + '.student_response', FormatAnswersScorm);}catch(exception){}
					
					try{
					API.SetValue('cmi.interactions.' + n + '.student_response_text', FormatAnswersScorm);}catch(exception){}
					
					try{
					API.SetValue('cmi.interactions.' + n + '.description', description);}catch(exception){}
					
					if (FormatcorrectAnswer != undefined && FormatcorrectAnswer != null && FormatcorrectAnswer != ""){
							
						try{
							API.SetValue("cmi.interactions." + n + ".correct_responses.0.pattern", FormatcorrectAnswer);
						}catch(exception){}
						
						try{
							API.SetValue("cmi.interactions." + n + ".correct_response_text", FormatcorrectAnswer);
						}catch(exception){}
					
					}
					
					try{
						var d = new Date();
						API.SetValue("cmi.interactions." + n + ".timestamp", ISODateString(d))
						logconsole("cmi.interactions." + n + ".timestamp : " + ISODateString(d));
					}catch(exception){}
					
					try{
					API.Commit('');}catch(exception){}
					
					//Temps
					try{
						var timefull = MillisecondsToTime2004((new Date()).getTime() - ScormStartTime);
						API.SetValue('cmi.core.session_time', timefull);
						API.Commit('');
					}catch(exception){}
					try{
						var timefull = MillisecondsToTime2004((new Date()).getTime() - ScormStartTime);
						API.SetValue('cmi.session_time', timefull);
						API.Commit('');
					}catch(exception){}
					
				}
				
			}
		}
	
	}
	
}

function sendLMSFinish(){
	if('function'==typeof(CheckLMSFinish)){
		ScormSubmitted = false;
		globalCompteurDecompt = false;
		CheckLMSFinish();
		$("#main").animate({marginTop : "-750px",height:"100px",opacity: 0},1500);
	}
}

function CheckLMSFinish(){
	
	if (API != null){
		
		if(ScormSubmitted == false){
			
			//SCORM 1.2
			if (typeof(API.LMSCommit) != "undefined"){
				
				try{
					API.LMSSetValue('cmi.core.session_time', MillisecondsToTime((new Date()).getTime() - ScormStartTime));
					API.LMSSetValue('cmi.core.lesson_status', 'completed');
					API.LMSCommit('');
				}catch(exception){}
				
				if (typeof(API.LMSFinish) != "undefined"){
					API.LMSFinish('');
				}
				
			}
			//SCORM 2004
			if (typeof(API.Terminate) != "undefined"){
				
				try{
				API.SetValue('cmi.core.lesson_status', 'completed');
				API.SetValue('cmi.lesson_status', 'completed');
				API.SetValue('cmi.completion_status', 'completed');
				API.Commit('');
				}catch(exception){}
				
				try{
				var timefull = MillisecondsToTime2004((new Date()).getTime() - ScormStartTime);
				API.SetValue('cmi.core.session_time', timefull);
				API.SetValue('cmi.session_time', timefull);
				logconsole("session_time = " + timefull);
				API.Commit('');
				}catch(exception){}
				
				API.Terminate('');
				logconsole("Terminate CheckLMSFinish");
			}
			
			ScormSubmitted = true;
			globalCompteurDecompt = false;
			
		}
	}
}

function CheckLMSLearnerName(){
	
	var userN = '';
	
	//SCORM 2004
	if (API != null){
		
		logconsole("CheckLMSLearnerName API.data.learner_name");
		if (typeof(API.data)!="undefined"){
			if (typeof(API.data.learner_name)!="undefined"){
				userN = API.data.learner_name;
			}
		}
		
		logconsole("cmi.core.student_name");
		if(userN==''){
			if (typeof(API.LMSGetValue)!="undefined"){
				userN = API.LMSGetValue("cmi.core.student_name") ;
			}
		}
		
		logconsole("CheckLMSLearnerName cmi.student_name");
		if(userN==''){
			if (typeof(API.LMSGetValue)!="undefined"){
				userN = API.LMSGetValue("cmi.student_name");
			}
		}
		
		logconsole("CheckLMSLearnerName cmi.core.student_id");
		if(userN==''){
			if (typeof(API.LMSGetValue)!="undefined"){
				userN = API.LMSGetValue("cmi.core.student_id");
			}
		}
		
	}

	return userN;

}

function SetScormIncomplete(){
	if (ScormSubmitted == true){
		return;
	}
	SetScormScore();
	if (API != null){
		//SCORM 1.2
		if (typeof(API.LMSSetValue) != "undefined") {
			API.LMSSetValue('cmi.core.lesson_status', 'incomplete');
			API.LMSSetValue('cmi.core.session_time', MillisecondsToTime((new Date()).getTime() - ScormStartTime));
			API.LMSCommit('');
		}
		//SCORM 2004
		if (typeof(API.Terminate) != "undefined") {
			API.SetValue('cmi.core.lesson_status', 'incomplete');
			API.SetValue('cmi.core.session_time', MillisecondsToTime((new Date()).getTime() - ScormStartTime));
			API.SetValue('cmi.lesson_status', 'incomplete');
			API.SetValue('cmi.session_time', MillisecondsToTime((new Date()).getTime() - ScormStartTime));
			API.Commit('');
		}
	}
}

var isScormFinish = false;

function SetScormComplete(){
	
	logconsole("SetScormComplete");
	
	if(isScormFinish==false){
		
		if (API != null){
			
			//SCORM 1.2
			if (typeof(API.LMSSetValue) != "undefined") {

				SetScormScore();
				API.LMSCommit('');
				
				if(autoFinishScore){
					CheckLMSFinish();
					API.LMSFinish('');
					isScormFinish = true;
				}
			}
			
			//SCORM 2004
			if (typeof(API.Terminate) != "undefined") {
				
				SetScormScore();
				API.Commit('');
				
				if(autoFinishScore){
					CheckLMSFinish();
					API.Terminate('');
					logconsole("Terminate SetScormComplete");
					isScormFinish = true;
				}
			}
			ScormSubmitted = true;

		}

	}


  if (typeof _envoyerNoteEleve === "function") _envoyerNoteEleve(typeof N_F !== "undefined" ? N_F : 0, "complete");
}

var ScormStartTime = (new Date()).getTime();
var SuspendData = '';

function SetScormTimedOut(){
	if (API != null){
		if (ScormSubmitted == false){
			
			//SCORM 1.2
			if (typeof(API.LMSSetValue) != "undefined") {
				SetScormScore();
				API.LMSSetValue('cmi.core.exit', 'time-out'); 
				API.LMSCommit('');
				CheckLMSFinish();
			}
			//SCORM 2004
			if (typeof(API.Terminate) != "undefined") {
				SetScormScore();
				API.SetValue('cmi.core.exit', 'time-out');
				API.SetValue('cmi.exit', 'time-out'); 
				API.Commit('');
				API.Terminate('');
			}

		}
	}
}

function SetScormComments(m){
	if (API != null){
		if (ScormSubmitted == false){

			//SCORM 1.2
			if (typeof(API.LMSSetValue) != "undefined") {
				API.LMSSetValue('cmi.comments', m); 
				API.LMSCommit('');
			}
			//SCORM 2004
			if (typeof(API.Terminate) != "undefined") {
				API.SetValue('cmi.comments', m); 
				API.Commit('');
			}
			
		}
	}
} 

//TIME RENDERING FUNCTION
function MillisecondsToTime(Seconds){
	Seconds = Math.round(Seconds/1000);
	var S = Seconds % 60;
	Seconds -= S;
	if (S < 10){S = '0' + S;}
	var M = (Seconds / 60) % 60;
	if (M < 10){M = '0' + M;}
	var H = Math.floor(Seconds / 3600);
	if (H < 10){H = '0' + H;}
	return H + ':' + M + ':' + S;
}

//TIME RENDERING FUNCTION
function MillisecondsToTime2004(Seconds){
	Seconds = Math.round(Seconds/1000);
	var S = Seconds % 60;
	Seconds -= S;
	if (S < 10){S = '0' + S;}
	var M = (Seconds / 60) % 60;
	if (M < 10){M = '0' + M;}
	var H = Math.floor(Seconds / 3600);
	if (H < 10){H = '0' + H;}
	return 'PT' + H + 'H' + M + 'M' + S + 'S';
}

//ISO Date String
function ISODateString(d) {
    function pad(n) {return n<10 ? '0'+n : n}
    return d.getUTCFullYear()+'-'
         + pad(d.getUTCMonth()+1)+'-'
         + pad(d.getUTCDate())+'T'
         + pad(d.getUTCHours())+':'
         + pad(d.getUTCMinutes())+':'
         + pad(d.getUTCSeconds())+'Z'
}

//SetScormScore
function SetScormScore(score){
	
	if(typeof(score) != "undefined"){
			
		if (score != null){
			if (API != null){
				//SCORM 1.2
				if (typeof(API.LMSSetValue) != "undefined") {
					API.LMSSetValue('cmi.core.score.raw', score);
				}
				//SCORM 2004
				if (typeof(API.Terminate) != "undefined") {
					API.SetValue('cmi.core.score.raw', score);
					API.SetValue('cmi.score.raw', score);
					API.SetValue('cmi.score.scaled', score/100);
				}
			}
			logconsole("SetScormScore " + score);
		}
		
	}
	
}

function escapeSco(unsafe){
	
	unsafe = unsafe.toLowerCase();
	unsafe = unsafe.replace(/,/g, "virgulebase")
	unsafe = unsafe.replace(/[^a-zA-Z0-9]/g,'-');
	unsafe = unsafe.replace(/virgulebase/g, ",")
	return unsafe;
	
}







// === PONT AUTOMATIQUE VERS PAGE ?L?VE ===
var scoreDejaTransmis = false;
function _envoyerNoteEleve(score, source) {
  var totalQuestions = (typeof N_T !== "undefined") ? parseFloat(N_T) : 0;
  var scoreNum = parseFloat(score);
  console.log("[SCORM BRIDGE]", source || "call", "score:", score, "N_F:", typeof N_F !== "undefined" ? N_F : "N/A", "N_T:", totalQuestions);

  if (source !== "complete" && isNaN(scoreNum) && totalQuestions <= 0) {
    return;
  }
  if (!scoreDejaTransmis && window.parent && window.parent !== window) {
    var noteSur20 = 0;
    if (totalQuestions > 0 && typeof N_F !== "undefined" && !isNaN(parseFloat(N_F))) {
      noteSur20 = +((parseFloat(N_F) / totalQuestions) * 20).toFixed(2);
    } else if (!isNaN(scoreNum)) {
      noteSur20 = scoreNum <= 20 ? +scoreNum.toFixed(2) : +((scoreNum / 100) * 20).toFixed(2);
    }
    noteSur20 = Math.max(0, Math.min(20, noteSur20));
    scoreDejaTransmis = true;
    console.log("[SCORM BRIDGE] Envoi QUIZ_RESULT -> note:", noteSur20);
    window.parent.postMessage({ type: "QUIZ_RESULT", note: noteSur20 }, "*");
  }
}


// === PONT AUTOMATIQUE VERS PAGE ÉLÈVE ===
var _dernierScoreEnvoye = null;
var _horodatageEnvoi = 0;

function _envoyerNoteEleve(score, origine) {
  if (!window.parent || window.parent === window) return;

  var totalQ = (typeof N_T !== "undefined") ? parseFloat(N_T) : 0;
  var bonnes = (typeof N_F !== "undefined") ? parseFloat(N_F) : NaN;
  var scoreNum = parseFloat(score);

  // Ignorer uniquement un appel initial vide avant toute question
  if (origine === "score" && isNaN(scoreNum) && totalQ <= 0) return;

  var noteSur20 = 0;
  if (totalQ > 0 && !isNaN(bonnes)) {
    noteSur20 = +((bonnes / totalQ) * 20).toFixed(2);
  } else if (!isNaN(scoreNum)) {
    noteSur20 = scoreNum <= 20 ? +scoreNum.toFixed(2) : +((scoreNum / 100) * 20).toFixed(2);
  }

  noteSur20 = Math.max(0, Math.min(20, noteSur20));

  // Eviter les doublons identiques dans les 2 secondes
  var maintenant = Date.now();
  if (_dernierScoreEnvoye === noteSur20 && (maintenant - _horodatageEnvoi) < 2000) {
    return;
  }

  _dernierScoreEnvoye = noteSur20;
  _horodatageEnvoi = maintenant;
  console.log("[PONT SCORM] Envoi QUIZ_RESULT :", noteSur20, "/ 20 (origine:", origine, ")");
  window.parent.postMessage({ type: "QUIZ_RESULT", note: noteSur20 }, "*");
}

(function () {
  var _origComplete = typeof window.SetScormComplete === "function" ? window.SetScormComplete : null;
  window.SetScormComplete = function () {
    var res = _origComplete ? _origComplete.apply(this, arguments) : undefined;
    _envoyerNoteEleve(typeof N_F !== "undefined" ? N_F : 0, "complete");
    return res;
  };
})();


// === PONT MULTI-SORTIES VERS PAGE ÉLÈVE ===
(function () {
  var dejaEnvoye = false;

  function calculerNoteSur20(valExterne) {
    var total = (typeof window.N_T !== "undefined") ? parseFloat(window.N_T) : 0;
    var bonnes = (typeof window.N_F !== "undefined") ? parseFloat(window.N_F) : NaN;
    var ext = parseFloat(valExterne);

    if (total > 0 && !isNaN(bonnes)) {
      return Math.max(0, Math.min(20, +((bonnes / total) * 20).toFixed(2)));
    }
    if (!isNaN(ext)) {
      var sur20 = ext <= 20 ? ext : (ext / 100) * 20;
      return Math.max(0, Math.min(20, +sur20.toFixed(2)));
    }
    return 0;
  }

  window._transmettreScoreParent = function (val, origine) {
    if (dejaEnvoye || !window.parent || window.parent === window) return;
    var note = calculerNoteSur20(val);
    dejaEnvoye = true;
    console.log("[PONT SCORM] Note calculee :", note, "/ 20 depuis", origine, "| N_F:", window.N_F, "N_T:", window.N_T, "val:", val);
    window.parent.postMessage({ type: "QUIZ_RESULT", note: note }, "*");
  };

  function envelopperFonction(nom) {
    var fn = window[nom];
    if (typeof fn !== "function" || fn._estEnveloppee) return;
    var wrapper = function () {
      var res = fn.apply(this, arguments);
      try {
        window._transmettreScoreParent(arguments[0], nom);
      } catch (e) {
        console.error("[PONT SCORM] Erreur hook " + nom + ":", e);
      }
      return res;
    };
    wrapper._estEnveloppee = true;
    window[nom] = wrapper;
  }

  setTimeout(function () {
    ["SetScormScore", "SetScormComplete", "LMSFinish", "CommitData"].forEach(envelopperFonction);
  }, 500);
})();


// جلب الأسئلة المعدلة من Supabase لـ module_path محدد
async function chargerQuestionsDepuisSupabase(modulePath) {
  const client = window.supabaseClient || window.supabase;
  if (!client || typeof client.from !== "function" || !modulePath) {
    return null;
  }

  try {
    const { data, error } = await client
      .from("quiz_questions")
      .select("*")
      .eq("module_path", modulePath)
      .eq("is_active", true)
      .order("order_index", { ascending: true });

    if (error) {
      console.warn("تعذر جلب الأسئلة من Supabase:", error);
      return null;
    }

    if (!Array.isArray(data) || data.length === 0) {
      return null;
    }

    return data.map((row) => ({
      id: row.question_id,
      question_id: row.question_id,
      type: row.question_type || "qcm",
      question_type: row.question_type || "qcm",
      question: row.question_text || "",
      question_text: row.question_text || "",
      media_url: row.media_url || null,
      options: Array.isArray(row.options_json) ? row.options_json : [],
      options_json: Array.isArray(row.options_json) ? row.options_json : [],
      interaction_config: row.interaction_config || {},
      correct_answer: row.correct_answer_json || {},
      correct_answer_json: row.correct_answer_json || {},
      explanation: row.explanation || "",
      points: Number(row.points ?? 1)
    }));
  } catch (err) {
    console.warn("خطأ غير متوقع أثناء قراءة Supabase:", err);
    return null;
  }
}


// --- بداية الربط الهجين مع Supabase والنسخة المحلية ---
function getActiveQuizModulePath(explicitPath) {
  if (explicitPath) return explicitPath;
  const activeSelect = document.querySelector("#moduleSelect, #quizModuleSelect, [data-module-path]");
  if (activeSelect) {
    return activeSelect.value || activeSelect.getAttribute("data-module-path") || window.currentModulePath || null;
  }
  return window.currentModulePath || null;
}

async function chargerQuestionsAvecFallback(modulePath, fallbackFn) {
  const targetModule = getActiveQuizModulePath(modulePath);
  const client = window.supabaseClient || window.supabase;

  if (client && typeof client.from === "function" && targetModule) {
    try {
      const { data, error } = await client
        .from("quiz_questions")
        .select("*")
        .eq("module_path", targetModule)
        .eq("is_active", true)
        .order("order_index", { ascending: true });

      if (!error && Array.isArray(data) && data.length > 0) {
        return data.map((row) => ({
          id: row.question_id,
          question_id: row.question_id,
          module_path: row.module_path,
          order_index: Number(row.order_index ?? 0),
          type: row.question_type || "qcm",
          question_type: row.question_type || "qcm",
          question: row.question_text || "",
          question_text: row.question_text || "",
          media_url: row.media_url || null,
          options: Array.isArray(row.options_json) ? row.options_json : [],
          options_json: Array.isArray(row.options_json) ? row.options_json : [],
          interaction_config: row.interaction_config || {},
          correct_answer: row.correct_answer_json || {},
          correct_answer_json: row.correct_answer_json || {},
          explanation: row.explanation || "",
          points: Number(row.points ?? 1),
          source: "supabase"
        }));
      }
    } catch (err) {
      console.warn("تعذر القراءة من Supabase، سيتم الرجوع للملف المحلي:", err);
    }
  }

  if (typeof fallbackFn === "function") {
    return await fallbackFn(targetModule);
  }
  return [];
}

async function enregistrerQuestionSupabaseEtLocal(questionData, exportJsonFile = false) {
  const targetModule = getActiveQuizModulePath(questionData?.module_path);
  const client = window.supabaseClient || window.supabase;

  const normalized = {
    module_path: targetModule || "default",
    module_label: questionData?.module_label || targetModule || "Module",
    question_id: String(questionData?.question_id ?? questionData?.id ?? Date.now()),
    order_index: Number(questionData?.order_index ?? 0),
    question_type: questionData?.question_type || questionData?.type || "qcm",
    question_text: questionData?.question_text || questionData?.question || "",
    media_url: questionData?.media_url || null,
    options_json: questionData?.options_json || questionData?.options || [],
    interaction_config: questionData?.interaction_config || {},
    correct_answer_json: questionData?.correct_answer_json || questionData?.correct_answer || {},
    explanation: questionData?.explanation || null,
    points: Number(questionData?.points ?? 1),
    is_active: questionData?.is_active !== false,
    updated_at: new Date().toISOString()
  };

  let savedToSupabase = false;
  if (client && typeof client.from === "function") {
    const { error } = await client
      .from("quiz_questions")
      .upsert([normalized], { onConflict: "module_path,question_id" });

    if (!error) {
      savedToSupabase = true;
    } else {
      console.error("خطأ أثناء الحفظ في Supabase:", error);
    }
  }

  try {
    const storageKey = "local_quiz_questions_" + normalized.module_path;
    const currentList = JSON.parse(localStorage.getItem(storageKey) || "[]");
    const idx = currentList.findIndex(
      (item) => String(item.question_id ?? item.id) === normalized.question_id
    );
    if (idx >= 0) {
      currentList[idx] = normalized;
    } else {
      currentList.push(normalized);
    }
    localStorage.setItem(storageKey, JSON.stringify(currentList, null, 2));

    if (exportJsonFile) {
      const blob = new Blob([JSON.stringify(currentList, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${normalized.module_path.replace(/[^a-zA-Z0-9_-]/g, "_")}_questions.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    }
  } catch (err) {
    console.warn("تعذر تحديث النسخة المحلية:", err);
  }

  return savedToSupabase;
}
// --- نهاية الربط الهجين مع Supabase والنسخة المحلية ---
