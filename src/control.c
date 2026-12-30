/**
   @file control.c

   @brief These subroutines deal with control, including I/O, units, and files.

   @author Rory Barnes ([RoryBarnes](https://github.com/RoryBarnes/))

   @date Jan 7 2015

*/

#include "vplanet.h"

void BodyCopyNULL(BODY *dest, BODY *src, int foo, int iNumBodies, int iBody) {
  // Nothing
}


/*
 * SORTING FUNCTIONS
 */

//! Case-insensitive `strcmp`
int strcicmp(char const *a, char const *b) {
  for (;; a++, b++) {
    int d = tolower(*a) - tolower(*b);
    if (d != 0 || !*a) {
      return d;
    }
  }
}

//! Dummy struct used to sort options
typedef struct {
  int index;
  char *name;
} SORTED_OPTIONS;

//! Dummy struct used to sort output
typedef struct {
  int index;
  char *name;
} SORTED_OUTPUT;

//! Comparison function for option names
int compare_option_names(const void *p, const void *q) {
  return strcicmp(((SORTED_OPTIONS *)p)->name, ((SORTED_OPTIONS *)q)->name);
}

//! Comparison function for output names
int compare_output_names(const void *p, const void *q) {
  return strcicmp(((SORTED_OUTPUT *)p)->name, ((SORTED_OUTPUT *)q)->name);
}

//! Sort the OPTIONS struct by name
void sort_options(OPTIONS *options, int sorted[]) {
  int iOpt;

  // Sort the options alphabetically by name
  SORTED_OPTIONS sorted_options[MODULEOPTEND];
  for (iOpt = 0; iOpt < MODULEOPTEND; iOpt++) {
    sorted_options[iOpt].index = iOpt;
    sorted_options[iOpt].name  = NULL;
    fvFormattedString(&sorted_options[iOpt].name, options[iOpt].cName);
  }
  qsort(sorted_options, MODULEOPTEND, sizeof(sorted_options[0]),
        compare_option_names);
  // Copy over to the array of indices
  for (iOpt = 0; iOpt < MODULEOPTEND; iOpt++) {
    sorted[iOpt] = sorted_options[iOpt].index;
  }
}

//! Sort the OUTPUT struct by name
void sort_output(OUTPUT *output, int sorted[]) {
  int iOpt;

  // Sort the output alphabetically by name
  SORTED_OUTPUT sorted_output[MODULEOUTEND];
  for (iOpt = 0; iOpt < MODULEOUTEND; iOpt++) {
    sorted_output[iOpt].index = iOpt;
    sorted_output[iOpt].name  = NULL;
    fvFormattedString(&sorted_output[iOpt].name, output[iOpt].cName);
  }
  qsort(sorted_output, MODULEOUTEND, sizeof(sorted_output[0]),
        compare_output_names);
  // Copy over to the array of indices
  for (iOpt = 0; iOpt < MODULEOUTEND; iOpt++) {
    sorted[iOpt] = sorted_output[iOpt].index;
  }
}

/*
 * Struct Initialization
 */

void InitializeFilesOptions(FILES *files, OPTIONS *options) {
  int iFile, iOption;

  for (iOption = 0; iOption < MODULEOPTEND; iOption++) {
    options[iOption].cFile = malloc(files->iNumInputs * sizeof(char *));
    for (iFile = 0; iFile < files->iNumInputs; iFile++) {
      options[iOption].iLine[iFile] = -1;
      options[iOption].cFile[iFile] = NULL;
      fvFormattedString(&options[iOption].cFile[iFile], "null");
    }
  }
}

void InitializeFiles(FILES *files, OPTIONS *options, char *sPrimaryFile,
                     char **saBodyFiles, int iNumBodies) {
  int iFile;

  files->iNumInputs = iNumBodies + 1;
  files->cLog       = NULL;
  files->Infile     = malloc(files->iNumInputs * sizeof(INFILE));
  files->Outfile    = malloc(iNumBodies * sizeof(OUTFILE));

  for (iFile = 0; iFile < files->iNumInputs; iFile++) {
    files->Infile[iFile].cIn = NULL;
    if (iFile == 0) {
      files->Infile[0].iNumLines = iGetNumLines(sPrimaryFile);
      fvFormattedString(&files->Infile[0].cIn, sPrimaryFile);
    } else {
      CheckFileExists(saBodyFiles[iFile - 1]);
      files->Infile[iFile].iNumLines = iGetNumLines(saBodyFiles[iFile - 1]);
      fvFormattedString(&files->Infile[iFile].cIn, saBodyFiles[iFile - 1]);

      files->Outfile[iFile - 1].cOut = NULL;
      // Outfile names assigned after reading in output file names
    }
    RecordCommentsAndWhiteSpace(&files->Infile[iFile]);
  }

  InitializeFilesOptions(files, options);
}

void InitializePropsAux(CONTROL *control, MODULE *module) {
  int iBody, iModule;

  control->fnPropsAux =
        malloc(control->Evolve.iNumBodies * sizeof(fnPropsAuxModule *));
  control->fnPropsAuxMulti =
        malloc(control->Evolve.iNumBodies * sizeof(fnPropsAuxModule *));

  for (iBody = 0; iBody < control->Evolve.iNumBodies; iBody++) {
    control->fnPropsAux[iBody] =
          malloc(module->iNumModules[iBody] * sizeof(fnPropsAuxModule));
    for (iModule = 0; iModule < module->iNumModules[iBody]; iModule++) {
      control->fnPropsAux[iBody][iModule] = &PropsAuxNULL;
    }

    if (module->iNumModules[iBody] > 0) {
      /* XXX Note that the number of elements here is really a permutation,
        but this should work for a while. */
      control->fnPropsAuxMulti[iBody] =
            malloc(2 * module->iNumModules[iBody] * sizeof(fnPropsAuxModule *));
    }
  }
}

void InitilizeForceBehavior(CONTROL *control, MODULE *module) {
  int iBody;

  control->fnForceBehavior =
        malloc(control->Evolve.iNumBodies * sizeof(fnForceBehaviorModule *));
  control->fnForceBehaviorMulti =
        malloc(control->Evolve.iNumBodies * sizeof(fnForceBehaviorModule *));
  control->iNumMultiForce = malloc(control->Evolve.iNumBodies * sizeof(int));
  for (iBody = 0; iBody < control->Evolve.iNumBodies; iBody++) {
    control->fnForceBehavior[iBody] =
          malloc(module->iNumModules[iBody] * sizeof(fnForceBehaviorModule));

    if (module->iNumModules[iBody] > 0) {
      /* XXX Note that the number of elements here is really a permutation,
        but this should work for a while. */
      control->fnForceBehaviorMulti[iBody] = malloc(
            2 * module->iNumModules[iBody] * sizeof(fnForceBehaviorModule *));
    }
  }
}

void InitializeControlModules(CONTROL *control, MODULE *module) {
  int iBody, iModule;

  for (iBody = 0; iBody < control->Evolve.iNumBodies; iBody++) {
    for (iModule = 0; iModule < module->iNumModules[iBody]; iModule++) {
      module->fnInitializeControl[iBody][iModule](control, iBody);
    }
  }
}

void InitializeHalt(CONTROL *control) {
  int iBody;

  control->Halt = malloc(control->Evolve.iNumBodies * sizeof(HALT));
  for (iBody = 0; iBody < control->Evolve.iNumBodies; iBody++) {
    // No default is assigned when dHaltMaxMutualInc is read
    control->Halt[iBody].dMaxMutualInc = 0;
  }
}

void InitializeIo(CONTROL *control) {
  int iBody;

  control->Io.baRocheMessage = malloc(control->Evolve.iNumBodies * sizeof(int));
  control->Io.baCassiniOneMessage =
        malloc(control->Evolve.iNumBodies * sizeof(int));
  control->Io.baCassiniTwoMessage =
        malloc(control->Evolve.iNumBodies * sizeof(int));
  control->Io.baEnterHZMessage =
        malloc(control->Evolve.iNumBodies * sizeof(int));
  for (iBody = 0; iBody < control->Evolve.iNumBodies; iBody++) {
    control->Io.baRocheMessage[iBody]      = 0;
    control->Io.baCassiniOneMessage[iBody] = 0;
    control->Io.baCassiniTwoMessage[iBody] = 0;
    control->Io.baEnterHZMessage[iBody]    = 0;
  }
  control->Io.bDeltaTimeMessage = 0;
  control->Io.bMutualIncMessage = 0;
  // Initialize this value, too. Probably need a whole new structure for
  // CheckProgress
  control->Io.dMaxMutualInc = 0;
}

void InitializeControl(CONTROL *control, MODULE *module) {

  InitializePropsAux(control, module);
  InitializeIo(control);
  InitilizeForceBehavior(control, module);
  InitializeHalt(control);
  InitializeControlModules(control, module);

  control->bOutputLapl = 0;
  control->iMassRad    = malloc(control->Evolve.iNumBodies * sizeof(int));
}

/**
  This function performs the following tasks:

  1) Allocates control->Evolve.fnBodyCopy, iNumMultiProps, tmpUpdate, daDeriv,
     and control->iNumMultiProps.
  2) Initializes control->bOrbiters
  3) Initializes control->Evolve.iNumModules

 */
void InitializeControlEvolve(BODY *body, CONTROL *control, MODULE *module,
                             UPDATE *update) {
  int iBody, iModule, iSubStep;

  control->Evolve.fnBodyCopy =
        malloc(control->Evolve.iNumBodies * sizeof(fnBodyCopyModule *));
  control->Evolve.iNumModules =
        malloc(control->Evolve.iNumBodies * sizeof(int));
  control->iNumMultiProps = malloc(control->Evolve.iNumBodies * sizeof(int));
  control->Evolve.tmpUpdate =
        malloc(control->Evolve.iNumBodies * sizeof(UPDATE));

  control->Evolve.tmpBody = malloc(control->Evolve.iNumBodies * sizeof(BODY));
  InitializeBodyModules(&control->Evolve.tmpBody, control->Evolve.iNumBodies);

  for (iBody = 0; iBody < control->Evolve.iNumBodies; iBody++) {
    control->Evolve.fnBodyCopy[iBody] =
          malloc(module->iNumModules[iBody] * sizeof(fnBodyCopyModule));

    for (iModule = 0; iModule < module->iNumModules[iBody]; iModule++) {
      control->Evolve.fnBodyCopy[iBody][iModule] = &BodyCopyNULL;
    }
  }

  control->Evolve.daExplicitRate =
        malloc(control->Evolve.iNumBodies * sizeof(double *));

  /* Currently this only matters for RK4 integration. This should
     be generalized for any integration method. */
  if (control->Evolve.iOneStep == RUNGEKUTTA) {
    control->Evolve.daDeriv     = malloc(4 * sizeof(double **));
    control->Evolve.daDerivProc = malloc(4 * sizeof(double ***));
    for (iSubStep = 0; iSubStep < 4; iSubStep++) {
      control->Evolve.daDeriv[iSubStep] =
            malloc(control->Evolve.iNumBodies * sizeof(double *));
      control->Evolve.daDerivProc[iSubStep] =
            malloc(control->Evolve.iNumBodies * sizeof(double **));
    }
  }

  // Default to no orbiting bodies
  control->bOrbiters = 0;

  /* First we must determine all the primary variables. The user may not
     input them, but instead a redundant variable. Yet these need to be
     defined before we can call InitializeUpdate. */

  for (iBody = 0; iBody < control->Evolve.iNumBodies; iBody++) {
    /* First pass NumModules from MODULE -> CONTROL->EVOLVE */
    control->Evolve.iNumModules[iBody] = module->iNumModules[iBody];

    // If any body has an orbit related module initialized, we have orbiters!
    if (body[iBody].bEqtide || body[iBody].bDistOrb || body[iBody].bPoise ||
        body[iBody].bAtmEsc || body[iBody].bGalHabit || body[iBody].bSpiNBody) {
      control->bOrbiters = 1;
    }
    // Why does bUsingDistOrb exist? Why can't body[iBody].bDistOrb work?
    if (!body[iBody].bDistOrb) {
      control->Evolve.bUsingDistOrb = 0;
    }
  }
}

/*
 * Help functions
 */

void PrintFileTypes(int iFileType, int bPadString) {
  if (iFileType == 0) {
    if (bPadString)
      printf("Primary Only                                                    "
             " ");
    else
      printf("Primary Only");
  } else if (iFileType == 1) {
    if (bPadString)
      printf("Body Only                                                       "
             " ");
    else
      printf("Body Only");
  } else if (iFileType == 2) {
    if (bPadString)
      printf("Any                                                             "
             " ");
    else
      printf("Any");
  }
}

/**
  Print the spaces that pad a field of the long help's table to its width. A
  text as wide as the field or wider gets none and overflows the column; the
  width is not subtracted as an unsigned length, which wrapped around and
  printed spaces without end.

  @param cText Text already printed in the field
  @param iFieldWidth Width of the field in characters
*/
static void fnPrintFieldPadding(const char *cText, int iFieldWidth) {
  int iSpaces = iFieldWidth - (int)strlen(cText);

  if (iSpaces > 0) {
    printf("%*s", iSpaces, "");
  }
}

void WriteDescription(char cLongDescr[], char cDescr[], int iMaxChars) {
  int bFoo;
  int iCharsLeft, iWord, iLineWord, iLine, iNumWords, iLineWordNow, iChar;
  char cDescription[MAXARRAY][OPTLEN];
  char **cLine;

  cLine = malloc(MAXARRAY * sizeof(char *));
  for (iWord = 0; iWord < MAXARRAY; iWord++) {
    cLine[iWord] = NULL;
  }

  for (iLineWordNow = 0; iLineWordNow < MAXARRAY; iLineWordNow++) {
    memset(cDescription[iLineWordNow], '\0', OPTLEN);
  }

  // Try Long Description first
  GetWords(cLongDescr, cDescription, &iNumWords, &bFoo);
  if (memcmp(cDescription[0], "null", 4) == 0) {
    // No long description, try short
    memset(cDescription[0], '\0', OPTLEN);
    GetWords(cDescr, cDescription, &iNumWords, &bFoo);
  }

  iCharsLeft = iMaxChars;
  iWord      = 0; // counter for word in description
  iLineWord  = 0; // counter for word in line
  iLine      = 0;

  while (iWord < iNumWords) {
    // Extra two is for spaces on either side
    while (iCharsLeft > iCharsLeft - strlen(cDescription[iWord]) - 2) {
      fvFormattedString(&cLine[iLineWord], cDescription[iWord]);
      // extra 1 for space
      iCharsLeft -= (strlen(cLine[iLineWord]) + 1);
      iWord++;
      iLineWord++;
      if (iWord == iNumWords) {
        // Hit end of description inside inner loop
        break;
      }
    }
    // Line is full
    if (iLine == 0) {
      printf("| Description     || ");
    } else {
      printf("|                 || ");
    }
    for (iLineWordNow = 0; iLineWordNow < iLineWord; iLineWordNow++) {
      // write and erase
      printf("%s ", cLine[iLineWordNow]);
    }
    for (iChar = 0; iChar < iCharsLeft; iChar++) {
      printf(" ");
    }
    printf(" |\n");
    // Now reset counters
    iCharsLeft = iMaxChars;
    for (iLineWordNow = 0; iLineWordNow < MAXARRAY; iLineWordNow++) {
      cLine[iLineWordNow] = NULL;
    }
    iLine++;
    iLineWord = 0;
  }
  printf("+-----------------+--------------------------------------------------"
         "------------------+\n");
}


void WriteHelpOption(OPTIONS *options, int bLong) {
  int iMaxChars      = 65; // Max # of chars in value field
  int iMaxHeaderChar = 80; // Max # of chars in header


  if (memcmp(options->cName, "null", 4)) {

    if (bLong == 0) {

      // ** Short help **

      if (options->dNeg != 0) {
        printf("[-]");
      }
      printf("%s (", options->cName);

      // Cast
      if (options->iType == 0) {
        printf("Bool");
      } else if (options->iType == 1) {
        printf("Int");
      } else if (options->iType == 2) {
        printf("Double");
      } else if (options->iType == 3) {
        printf("String");
      } else if (options->iType == 10) {
        printf("Bool-Array");
      } else if (options->iType == 11) {
        printf("Int-Array");
      } else if (options->iType == 12) {
        printf("Double-Array");
      } else if (options->iType == 13) {
        printf("String-Array");
      }

      printf(") -- %s ", options->cDescr);

      if (options->dNeg != 0) {
        printf(" [Negative = %s] ", options->cNeg);
      }

      // allowed modules
      printf("{Modules = ");
      if (options->iModuleBit) {
        PrintModuleList(stdout, options->iModuleBit, 0);
      } else {
        printf("ALL");
      }
      printf("} ");

      // allowed input files
      printf("<Files = ");
      PrintFileTypes(options->iFileType, 0);
      printf("> ");

      // default (always last)
      printf("(Default = %s).\n", options->cDefault);
    } else {
      // ** Long help **
      // Header

      // Properties
      printf("+----------------------------------------------------------------"
             "----------------------+\n");
      printf("| **%s**", options->cName);
      fnPrintFieldPadding(options->cName, iMaxHeaderChar);
      printf(" |\n");
      // printf("+=================+====================================================================+\n");
      printf("+-----------------+----------------------------------------------"
             "----------------------+\n");

      WriteDescription(options->cLongDescr, options->cDescr, iMaxChars);

      // Type
      char *typestr;
      if (options->iType == 0) {
        typestr = "Bool";
      } else if (options->iType == 1) {
        typestr = "Int";
      } else if (options->iType == 2) {
        typestr = "Double";
      } else if (options->iType == 3) {
        typestr = "String";
      } else if (options->iType == 10) {
        typestr = "Bool-Array";
      } else if (options->iType == 11) {
        typestr = "Int-Array";
      } else if (options->iType == 12) {
        typestr = "Double-Array";
      } else if (options->iType == 13) {
        typestr = "String-Array";
      } else {
        fprintf(stderr, "ERROR: Unknown value for typestr in "
                        "control.c:WriteHelpOption.\n");
        exit(EXIT_UNITS);
      }
      printf("| Type            || %s", typestr);
      fnPrintFieldPadding(typestr, iMaxChars);
      printf(" |\n+-----------------+------------------------------------------"
             "--------------------------+\n");

      // Custom Unit
      if (options->bNeg == 1) {
        printf("| Custom unit     || %s", options->cNeg);
        fnPrintFieldPadding(options->cNeg, iMaxChars);
        printf(" |\n");
        printf("+-----------------+--------------------------------------------"
               "------------------------+\n");
      }


      if (options->iType == 2) {
        printf("| Dimension(s)    || %s", options->cDimension);
        fnPrintFieldPadding(options->cDimension, iMaxChars);
        printf(" |\n");
        printf("+-----------------+--------------------------------------------"
               "------------------------+\n");
      }


      // Module List
      if (options->iModuleBit) {
        printf("| Modules         || ");
        PrintModuleList(stdout, options->iModuleBit, 1);
        printf(" |\n");
      } else {
        printf("| Modules         || ALL                                       "
               "                        |\n");
      }
      printf("+-----------------+----------------------------------------------"
             "----------------------+\n");

      // File List
      printf("| Files           || ");
      PrintFileTypes(options->iFileType, 1);
      printf(" |\n");
      printf("+-----------------+----------------------------------------------"
             "----------------------+\n");

      // Default Value
      printf("| Default value   || %s", options->cDefault);
      fnPrintFieldPadding(options->cDefault, iMaxChars);
      printf(" |\n+-----------------+------------------------------------------"
             "--------------------------+\n");

      // Allowed Values
      if (memcmp(options->cValues, "null", 4)) {
        printf("| Allowed values  || %s", options->cValues);
        fnPrintFieldPadding(options->cValues, iMaxChars);
        printf(" |\n+-----------------+----------------------------------------"
               "----------------------------+"
               "\n\n");
      } else {
        printf("\n");
      }
    }
  }
}

void WriteHelpOutput(OUTPUT *output, int bLong) {
  int iMaxChars      = 65; // Max # of chars in value field
  int iMaxHeaderChar = 80; // Max # of chars in header

  if (memcmp(output->cName, "null", 4)) {
    if (bLong == 0) {
      // ** Short help **
      if (output->bNeg == 1) {
        printf("[-]");
      }
      printf("%s -- %s.", output->cName, output->cDescr);
      if (output->bNeg == 1) {
        printf(" [Negative = %s]", output->cNeg);
      }
      printf("\n");
    } else {
      // ** Long help **

      // Properties
      printf("+----------------------------------------------------------------"
             "----------------------+\n");
      printf("| **%s**", output->cName);
      fnPrintFieldPadding(output->cName, iMaxHeaderChar);
      printf(" |\n");
      printf("+=================+=============================================="
             "======================+\n");

      WriteDescription(output->cLongDescr, output->cDescr, iMaxChars);


      // Long description
      // if (memcmp(output->cLongDescr,"null",4)) {
      //     printf("\n**Overview**\n");
      //     printf("%s\n",output->cLongDescr);
      // } else {
      //   printf("**Description**           %s\n", output->cDescr);
      // }

      // Negative Option
      if (output->bNeg != 0) {
        printf("| Custom unit     || %s", output->cNeg);
        fnPrintFieldPadding(output->cNeg, iMaxChars);
        printf(" |\n");
        printf("+-----------------+--------------------------------------------"
               "------------------------+\n");
      }

      // Module List
      if (output->iModuleBit) {
        printf("| Modules         || ");
        PrintModuleList(stdout, output->iModuleBit, 1);
        printf(" |\n");
      } else {
        printf("| Modules         || ALL                                       "
               "                         |\n");
      }
      printf("+-----------------+----------------------------------------------"
             "----------------------+\n\n");

      // printf("\n");
      // printf("**Description**           %s\n", output->cDescr);
      // printf("+-----------------+------------------------------------+\n");
      //   // Long description
      // if (memcmp(output->cLongDescr,"null",4)) {
      //   printf("%s\n\n",output->cLongDescr);
      // }
    }
  }
}

void HelpOptions(OPTIONS *options, int bLong) {
  int iOpt;

  // Sort the OPTIONS struct
  int sorted[MODULEOPTEND];
  sort_options(options, sorted);

  if (!bLong) {
    printf("Format: [Negative forces units] Name -- Description [Negative "
           "unit] {Compatible modules} <Permited files> (Default value)\n\n");
  }
  for (iOpt = 0; iOpt < MODULEOPTEND; iOpt++) {
    WriteHelpOption(&options[sorted[iOpt]], bLong);
  }
}

void HelpOutput(OUTPUT *output, int bLong) {
  int iOut;

  // Sort the OUTPUT struct
  int sorted[MODULEOUTEND];
  sort_output(output, sorted);

  for (iOut = 0; iOut < MODULEOUTEND; iOut++) {
    WriteHelpOutput(&output[sorted[iOut]], bLong);
  }
}

void Help(OPTIONS *options, OUTPUT *output, char exe[], int bLong) {

  printf("\n\t\tHelp Message for %s\n\t\t", exe);
  char *pch = strchr(exe, '\0');
  int sz    = (int)(pch - exe) + 17;
  int i;
  for (i = 0; i < sz; i++) {
    printf("-");
  }
  printf("\n\n");

  printf("Lead Developer: Rory Barnes (rory@astro.washington.edu)\n\n");
  printf("\nVPLanet is a general purpose planetary evolution integrator. From "
         "the "
         "command\n");
  printf("line, enter one optional command line option and one file name, "
         "e.g.:\n\n"
         "> vplanet vpl.in\n\n"
         "where vpl.in is the \"primary\" input file consisting of options and "
         "a list\n"
         "of files that contain the initial conditions for all bodies in a "
         "system.\n"
         "The code then simulates planetary systen evolution forward or "
         "backward in\n"
         "time. This onboard help provides information regarding the input and "
         "output\n"
         "files, command line options, and each option and output parameter. "
         "For more\n"
         "more information, see "
         "https://virtualplanetarylaboratory.github.io/vplanet,\n"
         "or consult the examples directory.\n\n");

  printf("Support for VPLanet has been provided through grants by NASA, the "
         "NSF.\n\n");

  printf("====================   "
         "============================================================\n");
  printf("Command Line Options                          Description            "
         "              \n");
  printf("--------------------   "
         "------------------------------------------------------------\n");
  printf("-v, -verbose           -- Maximum verbosity, i.e. display all "
         "warnings and updates.\n");
  printf("-q, -quiet             -- No verbosity, i.e. nothing printed to "
         "device.\n");
  printf("-h, -help              -- Display short help.\n");
  printf("-H, -Help              -- Display extended help.\n");
  printf("====================   "
         "============================================================\n\n");

  printf("Input File Structure\n");
  printf("--------------------\n\n");
  printf("- Options must be the first string on the line and must be written\n"
         "  exactly as shown below; the options are case-sensitive.\n"
         "- All characters to the right of a # sign are treated as a comment\n"
         "  and are ignored. Blank lines are also ignored.\n"
         "- Options that take an array of arguments may span multiple lines if "
         "a $ is\n"
         "  placed at the end of the line.\n"
         "- Output parameters (the arguments to %s) are not case "
         "sensitive, and\n",
         options[OPT_OUTPUTORDER].cName);
  printf("  need only enough characters to be unambiguous.\n\n");

  printf("Output File Structure\n");
  printf("---------------------\n\n");
  printf("Output files consist columns of data separated by white space in\n"
         "the same order as listed in %s.\n\n",
         options[OPT_OUTPUTORDER].cName);
  printf("Input Options\n");
  printf("-------------\n\n");
  HelpOptions(options, bLong);

  printf("\n\nOutput Parameters\n");
  printf("---------------------\n\n");
  if (!bLong) {
    printf("Format: [Negative forces units] Name -- Description [Negative "
           "unit]\n\n");
  }
  printf("These options follow the argument %s.\n\n",
         options[OPT_OUTPUTORDER].cName);
  HelpOutput(output, bLong);

  exit(0);
}

/*
 * I/O
 */

void LineExit(char cFile[], int iLine) {
  fprintf(stderr, "\t%s: Line %d\n", cFile, iLine + 1);
  exit(EXIT_INPUT);
}

char *sLower(char cString[]) {
  int iPos;
  for (iPos = 0; cString[iPos]; iPos++) {
    cString[iPos] = tolower(cString[iPos]);
  }

  return cString;
}

void fprintd(FILE *fp, double x, int iExp, int iDig) {
  double dMin, dMax;

  dMax = pow(10, iExp);
  dMin = pow(10, -iExp);
  if ((fabs(x) > dMax || fabs(x) < dMin) && x != 0) {
    if (iDig == 0) {
      fprintf(fp, "%.0e", x);
    }
    if (iDig == 1) {
      fprintf(fp, "%.1e", x);
    }
    if (iDig == 2) {
      fprintf(fp, "%.2e", x);
    }
    if (iDig == 3) {
      fprintf(fp, "%.3e", x);
    }
    if (iDig == 4) {
      fprintf(fp, "%.4e", x);
    }
    if (iDig == 5) {
      fprintf(fp, "%.5e", x);
    }
    if (iDig == 6) {
      fprintf(fp, "%.6e", x);
    }
    if (iDig == 7) {
      fprintf(fp, "%.7e", x);
    }
    if (iDig == 8) {
      fprintf(fp, "%.8e", x);
    }
    if (iDig == 9) {
      fprintf(fp, "%.9e", x);
    }
    if (iDig == 10) {
      fprintf(fp, "%.10e", x);
    }
    if (iDig == 11) {
      fprintf(fp, "%.11e", x);
    }
    if (iDig == 12) {
      fprintf(fp, "%.12e", x);
    }
    if (iDig == 13) {
      fprintf(fp, "%.13e", x);
    }
    if (iDig == 14) {
      fprintf(fp, "%.14e", x);
    }
    if (iDig == 15) {
      fprintf(fp, "%.15e", x);
    }
    if (iDig == 16) {
      fprintf(fp, "%.16e", x);
    }
  } else {
    if (iDig == 0) {
      fprintf(fp, "%.0lf", x);
    }
    if (iDig == 1) {
      fprintf(fp, "%.1lf", x);
    }
    if (iDig == 2) {
      fprintf(fp, "%.2lf", x);
    }
    if (iDig == 3) {
      fprintf(fp, "%.3lf", x);
    }
    if (iDig == 4) {
      fprintf(fp, "%.4lf", x);
    }
    if (iDig == 5) {
      fprintf(fp, "%.5lf", x);
    }
    if (iDig == 6) {
      fprintf(fp, "%.6lf", x);
    }
    if (iDig == 7) {
      fprintf(fp, "%.7lf", x);
    }
    if (iDig == 8) {
      fprintf(fp, "%.8lf", x);
    }
    if (iDig == 9) {
      fprintf(fp, "%.9lf", x);
    }
    if (iDig == 10) {
      fprintf(fp, "%.10lf", x);
    }
    if (iDig == 11) {
      fprintf(fp, "%.11lf", x);
    }
    if (iDig == 12) {
      fprintf(fp, "%.12lf", x);
    }
    if (iDig == 13) {
      fprintf(fp, "%.13lf", x);
    }
    if (iDig == 14) {
      fprintf(fp, "%.14lf", x);
    }
    if (iDig == 15) {
      fprintf(fp, "%.15lf", x);
    }
    if (iDig == 16) {
      fprintf(fp, "%.16lf", x);
    }
  }
}

void AllocateStringMemory(char **sString, int iStringLength) {
  if (*sString != NULL) {
    free(*sString);
  }
  *sString = (char *)malloc((iStringLength) * sizeof(char));

  if (*sString == NULL) {
    fprintf(stderr, "ERROR: Failure in function AllocateStringMemory.\n");
    exit(EXIT_EXE);
  }
}

void fvFormattedString(char **sString, const char *sFormattedString, ...) {
  va_list vaArgs, vaArgsCopy;

  va_start(vaArgs, sFormattedString);
  va_copy(vaArgsCopy, vaArgs);

  int iStringLength = vsnprintf(NULL, 0, sFormattedString, vaArgs) + 1;
  va_end(vaArgs);

  AllocateStringMemory(sString, iStringLength);
  va_start(vaArgs, sFormattedString);
  vsnprintf(*sString, iStringLength, sFormattedString, vaArgsCopy);
  va_end(vaArgs);
  va_end(vaArgsCopy);
}

/*
 * Unit Conversions
 */

/* Return proper length conversion */
double fdUnitsLength(int iType) {
  if (iType == U_METER) {
    return 1;
  } else if (iType == U_CENTIMETER) {
    return 0.01;
  } else if (iType == U_KILOMETER) {
    return 1000;
  } else if (iType == U_SOLARRADIUS) {
    return RSUN;
  } else if (iType == U_EARTHRADIUS) {
    return REARTH;
  } else if (iType == U_JUPRADIUS) {
    return RJUP;
  } else if (iType == U_AU) {
    return AUM;
  } else {
    fprintf(stderr, "ERROR: Unknown iUnitLength %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

void fsUnitsLength(int iType, char **cUnit) {
  if (iType == U_METER) {
    fvFormattedString(cUnit, "m");
  } else if (iType == U_CENTIMETER) {
    fvFormattedString(cUnit, "cm");
  } else if (iType == U_KILOMETER) {
    fvFormattedString(cUnit, "km");
  } else if (iType == U_SOLARRADIUS) {
    fvFormattedString(cUnit, "Rsun");
  } else if (iType == U_EARTHRADIUS) {
    fvFormattedString(cUnit, "Rearth");
  } else if (iType == U_JUPRADIUS) {
    fvFormattedString(cUnit, "Rjupiter");
  } else if (iType == U_AU) {
    fvFormattedString(cUnit, "au");
  } else {
    fprintf(stderr, "ERROR: Unknown iUnitLength %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

/* Return proper time conversion */
double fdUnitsTime(int iType) {
  if (iType == U_SECOND) {
    return 1;
  } else if (iType == U_DAY) {
    return DAYSEC;
  } else if (iType == U_YEAR) {
    return YEARSEC;
  } else if (iType == U_MYR) {
    return 1e6 * YEARSEC;
  } else if (iType == U_GYR) {
    return 1e9 * YEARSEC;
  } else {
    fprintf(stderr, "ERROR: Unknown iUnitTime: %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

void fsUnitsTime(int iType, char **cUnit) {
  if (iType == U_SECOND) {
    fvFormattedString(cUnit, "sec");
  } else if (iType == U_DAY) {
    fvFormattedString(cUnit, "day");
  } else if (iType == U_YEAR) {
    fvFormattedString(cUnit, "year");
  } else if (iType == U_MYR) {
    fvFormattedString(cUnit, "Myr");
  } else if (iType == U_GYR) {
    fvFormattedString(cUnit, "Gyr");
  } else {
    fprintf(stderr, "ERROR: Unknown iUnitTime: %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

double fdUnitsMass(int iType) {
  if (iType == U_KILOGRAM) {
    return 1;
  } else if (iType == U_GRAM) {
    return 1e-3;
  } else if (iType == U_SOLARMASS) {
    return MSUN;
  } else if (iType == U_EARTHMASS) {
    return MEARTH;
  } else if (iType == U_JUPITERMASS) {
    return MJUP;
  } else if (iType == U_NEPTUNEMASS) {
    return MNEP;
  } else {
    fprintf(stderr, "ERROR: Unknown iUnitMass: %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

void fsUnitsMass(int iType, char **cUnit) {
  if (iType == U_KILOGRAM) {
    fvFormattedString(cUnit, "kg");
  } else if (iType == U_GRAM) {
    fvFormattedString(cUnit, "gm");
  } else if (iType == U_SOLARMASS) {
    fvFormattedString(cUnit, "Msun");
  } else if (iType == U_EARTHMASS) {
    fvFormattedString(cUnit, "Mearth");
  } else if (iType == U_JUPITERMASS) {
    fvFormattedString(cUnit, "Mjupiter");
  } else if (iType == U_NEPTUNEMASS) {
    fvFormattedString(cUnit, "Mneptune");

  } else {
    fprintf(stderr, "ERROR: Unknown iUnitMass: %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

double fdUnitsAngle(int iType) {
  if (iType == U_RADIANS) {
    return 1;
  } else if (iType == U_DEGREES) {
    return DEGRAD;
  } else {
    fprintf(stderr, "ERROR: Unknown Angle type %d\n.", iType);
    exit(EXIT_UNITS);
  }
}

void fsUnitsAngle(int iType, char **cUnit) {
  if (iType == U_RADIANS) {
    fvFormattedString(cUnit, "rad");
  } else if (iType == U_DEGREES) {
    fvFormattedString(cUnit, "deg");
  } else {
    fprintf(stderr, "ERROR: Unknown Angle type %d\n.", iType);
    exit(EXIT_UNITS);
  }
}

void fsUnitsViscosity(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s^2/%s", cUnitLength, cUnitTime);
  free(cUnitLength);
  free(cUnitTime);
}

void fsUnitsAngMom(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s*%s^2/%s", cUnitMass, cUnitLength, cUnitTime);
  free(cUnitMass);
  free(cUnitLength);
  free(cUnitTime);
}

void fsUnitsDensity(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitLength = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsLength(units->iLength, &cUnitLength);
  fvFormattedString(cUnit, "%s/%s^3", cUnitMass, cUnitLength);
  free(cUnitMass);
  free(cUnitLength);
}

void fsUnitsVel(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s/%s", cUnitLength, cUnitTime);
  free(cUnitTime);
  free(cUnitLength);
}

void fsUnitsRate(int iType, char **cUnit) {
  char *cUnitTime = NULL;

  fsUnitsTime(iType, &cUnitTime);
  fvFormattedString(cUnit, "/%s", cUnitTime);
  free(cUnitTime);
}

void fsUnitsRateSquared(int iType, char **cUnit) {
  char *cUnitTime = NULL;

  fsUnitsTime(iType, &cUnitTime);
  fvFormattedString(cUnit, "/%s^2", cUnitTime);
  free(cUnitTime);
}


void fsUnitsAngRate(UNITS *units, char **cUnit) {
  char *cUnitAngle = NULL, *cUnitTime = NULL;

  fsUnitsAngle(units->iAngle, &cUnitAngle);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s/%s", cUnitAngle, cUnitTime);
  free(cUnitTime);
  free(cUnitAngle);
}

void fsUnitsEnergy(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);

  fvFormattedString(cUnit, "%s*%s^2/%s^2", cUnitMass, cUnitLength, cUnitTime);
  free(cUnitMass);
  free(cUnitLength);
  free(cUnitTime);
}

double fdUnitsEnergy(int iTime, int iMass, int iLength) {
  double dConversion = fdUnitsMass(iMass) * fdUnitsLength(iLength) *
                       fdUnitsLength(iLength) /
                       (fdUnitsTime(iTime) * fdUnitsTime(iTime));
  return dConversion;
}

void fsUnitsPower(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);

  fvFormattedString(cUnit, "%s*%s^2/%s^3", cUnitMass, cUnitLength, cUnitTime);
  free(cUnitMass);
  free(cUnitLength);
  free(cUnitTime);
}

double fdUnitsPower(int iTime, int iMass, int iLength) {
  return fdUnitsMass(iMass) * fdUnitsLength(iLength) * fdUnitsLength(iLength) /
         (fdUnitsTime(iTime) * fdUnitsTime(iTime) * fdUnitsTime(iTime));
}

void fsUnitsEnergyFlux(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitTime = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsTime(units->iTime, &cUnitTime);

  fvFormattedString(cUnit, "%s/%s^3", cUnitMass, cUnitTime);
  free(cUnitMass);
  free(cUnitTime);
}

double fdUnitsEnergyFlux(int iTime, int iMass, int iLength) {
  double dTmp;

  dTmp = fdUnitsPower(iTime, iMass, iLength);
  return dTmp / (fdUnitsLength(iLength) * fdUnitsLength(iLength));
}

double fdUnitsTemp(double dTemp, int iOldType, int iNewType) {
  if (iOldType == U_KELVIN) {
    if (iNewType == U_CELSIUS) {
      /* Kelvin -> Celsius */
      return dTemp - KELVINZEROCELSIUS;
    } else if (iNewType == U_FARENHEIT) {
      /* Kelvin to Farenheit */
      return (dTemp - KELVINZEROCELSIUS) * 1.8 + 32;
    } else if (iNewType == U_KELVIN) {
      return dTemp;
    } else {
      fprintf(stderr, "ERROR: Unknown Temperature type %d.\n", iNewType);
      exit(EXIT_UNITS);
    }
  } else if (iOldType == U_CELSIUS) {
    if (iNewType == U_KELVIN) {
      /* Celsius -> Kelvin */
      return dTemp + KELVINZEROCELSIUS;
    } else if (iNewType == U_FARENHEIT) {
      /* Celsius -> Farenheit */
      return (1.8 * dTemp) + 32;
    } else if (iNewType == U_CELSIUS) {
      return dTemp;
    } else {
      fprintf(stderr, "ERROR: Unknown Temperature type %d.\n", iNewType);
      exit(EXIT_UNITS);
    }
  } else if (iOldType == U_FARENHEIT) {
    if (iNewType == U_KELVIN) {
      /* Farenheit -> Kelvin */
      return (dTemp - 32) / 1.8 + KELVINZEROCELSIUS;
    } else if (iNewType == U_CELSIUS) {
      /* Farenheit -> Celsius */
      return (dTemp - 32) / 1.8;
    } else if (iNewType == U_FARENHEIT) {
      return dTemp;
    } else {
      fprintf(stderr, "ERROR: Unknown Temperature type %d.\n", iNewType);
      exit(EXIT_UNITS);
    }
  } else {
    fprintf(stderr, "ERROR: Unknown Temperature type %d.\n", iOldType);
    exit(EXIT_UNITS);
  }
}

void fsUnitsTemp(int iType, char **cUnit) {
  if (iType == U_KELVIN) {
    fvFormattedString(cUnit, "K");
  } else if (iType == U_CELSIUS) {
    fvFormattedString(cUnit, "Celsius");
  } else if (iType == U_FARENHEIT) {
    fvFormattedString(cUnit, "F");
  } else {
    fprintf(stderr, "ERROR: Unknown iUnitTemp %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

// XXX This looks fishy. Should time also be checked here
void fsUnitsTempRate(int iType, char **cUnit) {
  if (iType == U_KELVIN) {
    fvFormattedString(cUnit, "K/s");
  } else if (iType == U_CELSIUS) {
    fvFormattedString(cUnit, "C/s");
  } else if (iType == U_FARENHEIT) {
    fvFormattedString(cUnit, "F/s");
  } else {
    fprintf(stderr, "ERROR: Unknown iUnitTempRate %d.\n", iType);
    exit(EXIT_UNITS);
  }
}

/* Return proper velocity conversion (numeric version) */
double fdUnitsVel(UNITS *units) {
  double dConversion =
        fdUnitsLength(units->iLength) / fdUnitsTime(units->iTime);
  return dConversion;
}

/* Particle flux units */
void fsUnitsParticleFlux(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s^-2 %s^-1", cUnitLength, cUnitTime);
  free(cUnitLength);
  free(cUnitTime);
}

double fdUnitsParticleFlux(UNITS *units) {
  double dTmp;

  dTmp = 1. / (fdUnitsLength(units->iLength) * fdUnitsLength(units->iLength) *
               fdUnitsTime(units->iTime));
  return dTmp;
}

/* Volume rate (meter cubed per second) units */
void fsUnitsMeterCubedPerSecond(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s^3/%s", cUnitLength, cUnitTime);
  free(cUnitLength);
  free(cUnitTime);
}

double fdUnitsMeterCubedPerSecond(UNITS *units) {
  double dConversion =
        pow(fdUnitsLength(units->iLength), 3) / fdUnitsTime(units->iTime);
  return dConversion;
}

/* Pressure units */
double fdUnitsPressure(UNITS *units) {
  double dConversion = fdUnitsMass(units->iMass) /
                       fdUnitsLength(units->iLength) /
                       (fdUnitsTime(units->iTime) * fdUnitsTime(units->iTime));
  return dConversion;
}

void fsUnitsPressure(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitMass = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s/%s/%s^2", cUnitMass, cUnitLength, cUnitTime);
  free(cUnitLength);
  free(cUnitMass);
  free(cUnitTime);
}

/* Charge units */
void fsUnitsCharge(char **cUnit) {
  fvFormattedString(cUnit, "C");
}

double fdUnitsCharge(void) {
  return 1;
}

/* Mass rate units */
void fsUnitsMassRate(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitTime = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s/%s", cUnitMass, cUnitTime);
  free(cUnitTime);
  free(cUnitMass);
}

double fdUnitsMassRate(UNITS *units) {
  double dConversion = fdUnitsMass(units->iMass) / fdUnitsTime(units->iTime);
  return dConversion;
}

/* Length per temperature units */
void fsUnitsLengthPerTemperature(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitTemp = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTemp(units->iTemp, &cUnitTemp);
  fvFormattedString(cUnit, "%s/%s", cUnitLength, cUnitTemp);
  free(cUnitTemp);
  free(cUnitLength);
}

double fdUnitsLengthPerTemperature(UNITS *units, double dTemp) {
  double dTempFactor;

  if (units->iTemp == U_CELSIUS || units->iTemp == U_KELVIN) {
    dTempFactor = 1;
  } else if (units->iTemp == U_FARENHEIT) {
    dTempFactor = 5. / 9;
  } else {
    fprintf(stderr, "Unknown temperature unit.\n");
    exit(EXIT_UNITS);
  }
  double dConversion = fdUnitsLength(units->iLength) / dTempFactor;
  return dConversion;
}

/* Force units */
void fsUnitsForce(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitMass = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s*%s/%s^2", cUnitMass, cUnitLength, cUnitTime);
  free(cUnitMass);
  free(cUnitTime);
  free(cUnitLength);
}

double fdUnitsForce(UNITS *units) {
  double dConversion = fdUnitsLength(units->iLength) *
                       fdUnitsMass(units->iMass) /
                       (fdUnitsTime(units->iTime) * fdUnitsTime(units->iTime));
  return dConversion;
}

/* Power per length per temperature (thermal conductivity) units */
void fsUnitsPowerPerLengthPerTemperature(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitPower = NULL, *cUnitTemp = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsPower(units, &cUnitPower);
  fsUnitsTemp(units->iTemp, &cUnitTemp);
  fvFormattedString(cUnit, "%s/%s/%s", cUnitPower, cUnitLength, cUnitTemp);
  free(cUnitPower);
  free(cUnitTemp);
  free(cUnitLength);
}

double fdUnitsPowerPerLengthPerTemperature(UNITS *units, double dTemp) {
  double dConversion =
        fdUnitsPower(units->iTime, units->iMass, units->iLength) /
        fdUnitsLength(units->iLength) /
        fdUnitsTemp(dTemp, U_KELVIN, units->iTemp);
  return dConversion;
}

/* Length squared per time cubed units */
void fsUnitsLengthSquaredPerTimeCubed(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s^2/%s^3", cUnitLength, cUnitTime);
  free(cUnitTime);
  free(cUnitLength);
}

double fdUnitsLengthSquaredPerTimeCubed(UNITS *units) {
  double dConversion = fdUnitsLength(units->iLength) *
                       fdUnitsLength(units->iLength) /
                       pow(fdUnitsTime(units->iTime), 3);
  return dConversion;
}

/* Acceleration units */
void fsUnitsAcceleration(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s/%s^2", cUnitLength, cUnitTime);
  free(cUnitTime);
  free(cUnitLength);
}

double fdUnitsAcceleration(UNITS *units) {
  double dConversion = fdUnitsLength(units->iLength) /
                       (fdUnitsTime(units->iTime) * fdUnitsTime(units->iTime));
  return dConversion;
}

/* Charge per time per length squared (current density) units */
void fsUnitsChargePerTimePerLengthSquared(UNITS *units, char **cUnit) {
  char *cUnitCharge = NULL, *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsCharge(&cUnitCharge);
  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s/%s/%s^2", cUnitCharge, cUnitLength, cUnitTime);
  free(cUnitTime);
  free(cUnitLength);
  free(cUnitCharge);
}

double fdUnitsChargePerTimePerLengthSquared(UNITS *units) {
  double dConversion = fdUnitsCharge() / fdUnitsLength(units->iLength) /
                       (fdUnitsTime(units->iTime) * fdUnitsTime(units->iTime));
  return dConversion;
}

/* Energy per temperature per mass (specific heat) units */
void fsUnitsEnergyPerTemperaturePerMass(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitEnergy = NULL, *cUnitTemp = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsEnergy(units, &cUnitEnergy);
  fsUnitsTemp(units->iTemp, &cUnitTemp);
  fvFormattedString(cUnit, "%s/%s/%s", cUnitEnergy, cUnitTemp, cUnitMass);
  free(cUnitEnergy);
  free(cUnitTemp);
  free(cUnitMass);
}

double fdUnitsEnergyPerTemperaturePerMass(UNITS *units, double dTemp) {
  double dConversion =
        fdUnitsEnergy(units->iTime, units->iMass, units->iLength) /
        fdUnitsMass(units->iMass) / fdUnitsTemp(dTemp, U_KELVIN, units->iTemp);
  return dConversion;
}

/* Angular momentum units (expanded version) */
void fsUnitsAngularMomentum(UNITS *units, char **cUnit) {
  char *cUnitMass = NULL, *cUnitLength = NULL, *cUnitTime = NULL;

  fsUnitsMass(units->iMass, &cUnitMass);
  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTime(units->iTime, &cUnitTime);
  fvFormattedString(cUnit, "%s*%s^2/%s", cUnitMass, cUnitLength, cUnitTime);
  free(cUnitMass);
  free(cUnitLength);
  free(cUnitTime);
}

double fdUnitsAngularMomentum(UNITS *units) {
  double dConversion =
        fdUnitsMass(units->iMass) * fdUnitsLength(units->iLength) *
        fdUnitsLength(units->iLength) / fdUnitsTime(units->iTime);
  return dConversion;
}

/* Mass per area (surface density) units */
void fsUnitsMassPerArea(UNITS *units, char **cUnit) {
  char *cUnitLength = NULL, *cUnitMass = NULL;

  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsMass(units->iMass, &cUnitMass);
  fvFormattedString(cUnit, "%s/%s^2", cUnitMass, cUnitLength);
  free(cUnitMass);
  free(cUnitLength);
}

double fdUnitsMassPerArea(UNITS *units) {
  double dConversion =
        fdUnitsMass(units->iMass) /
        (fdUnitsLength(units->iLength) * fdUnitsLength(units->iLength));
  return dConversion;
}

/* Energy flux per temperature units */
void fsUnitsEnergyFluxPerTemperature(UNITS *units, char **cUnit) {
  char *cUnitPower = NULL, *cUnitLength = NULL, *cUnitTemp = NULL;

  fsUnitsPower(units, &cUnitPower);
  fsUnitsLength(units->iLength, &cUnitLength);
  fsUnitsTemp(units->iTemp, &cUnitTemp);
  fvFormattedString(cUnit, "%s/%s^2/%s", cUnitPower, cUnitLength, cUnitTemp);
  free(cUnitPower);
  free(cUnitLength);
  free(cUnitTemp);
}

double fdUnitsEnergyFluxPerTemperature(UNITS *units, int iOldTemp, int iNewTemp,
                                       double dTemp) {
  double dConversion =
        fdUnitsPower(units->iTime, units->iMass, units->iLength) /
        (fdUnitsLength(units->iLength) * fdUnitsLength(units->iLength)) /
        fdUnitsTemp(dTemp, iOldTemp, iNewTemp);
  return dConversion;
}

/*
 * FILES struct functions
 */

void InfileCopy(INFILE *dest, INFILE *src) {
  int iLine;

  fvFormattedString(&dest->cIn, src->cIn);
  for (iLine = 0; iLine < src->iNumLines; iLine++) {
    dest->bLineOK[iLine] = src->bLineOK[iLine];
  }
}
